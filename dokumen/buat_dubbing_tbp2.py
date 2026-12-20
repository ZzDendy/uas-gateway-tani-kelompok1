#!/usr/bin/env python3
"""Bangun dubbing + klip intro untuk video TBP-2 Kelompok 1 ("Gateway Tani").

Alur:
  1. Deteksi scene cut video dasar, cocokkan dengan peta waktu naskah.
  2. Sintesis edge-tts tiap bagian (atau pakai rekaman anggota bila bagian
     punya field "audio"), rakit per segmen, percepat dengan atempo
     (maksimum 1,12x) kalau audio melebihi jendela - 0,6 dtk. Rekaman asli
     dipakai apa adanya (tanpa time-stretch).
  3. Susun trek narasi 690,1 dtk + loudnorm, mux ke video dasar (video copy).
  4. Render klip intro 1080p30 dengan PIL, durasi = audio intro + 1,2 dtk.
  5. Gabung intro + video dasar bernada dengan concat (video crf 18 medium).
  6. Verifikasi ffprobe dan tulis laporan JSON.

Pemakaian:
    /home/dendy/Documents/Tugas/SO/.venv/bin/python dokumen/buat_dubbing_tbp2.py
    ... --naskah /tmp/dubbing-tbp2/fixture.json --keluaran /tmp/dubbing-tbp2

Berkas bawaan:
    naskah   : dokumen/dubbing-tbp2.json
    keluaran : dokumen/
Dengan --naskah selain bawaan, berkas video/audio diberi nama uji-* agar tidak
tertukar dengan keluaran final.
"""
from __future__ import annotations

import argparse
import array
import asyncio
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

AKAR = Path(__file__).resolve().parent.parent
DOK = AKAR / "dokumen"
VIDEO_DASAR = DOK / "TBP-2_Video_Dasar_Kelompok1.mp4"
NASKAH_BAWAAN = DOK / "dubbing-tbp2.json"
KERJA = Path("/tmp/dubbing-tbp2")
DASAR_BERNADA = KERJA / "dasar-bernada.mp4"
TTS_CACHE = KERJA / "cache-tts"

# Peta waktu naskah (dtk) yang harus cocok dengan scene cut video dasar.
BATAS_NASKAH = [46.5, 91.0, 113.0, 142.433, 188.933, 273.433, 362.933, 511.2, 544.933, 593.933]
TOLERANSI_BATAS = 2.5
CARI_BATAS = 10.0
# "selesai" segmen terakhir dalam 0,5 dtk dari durasi video (mis. 690,0 vs 690,1) = akhir video.
AKHIR_TOLERANSI = 0.5
# Ambang 0,35 hanya menangkap potongan keras (demo); transisi slide berlatar
# putih berskor 0,10-0,16, jadi ambang diturunkan ke 0,05.
AMBANG_SCENE = 0.05
AMBANG_KUAT = 0.35

SR = 48000
FPS = 30
JEDA_DEFAULT = 0.3
AWAL_SEGMEN = 0.15
AKHIR_SEGMEN = 0.35
CADANGAN_JENDELA = 0.6
TOLERANSI_AUDIO = 0.002
ATEMPO_MAKS = 1.12
LOUDNORM = "loudnorm=I=-16:TP=-1.5:LRA=11"

INTRO_TAMBAHAN = 1.2
INTRO_AUDIO_MULAI = 0.6
TARGET_VIDEO_MIN = 22.0
TARGET_VIDEO_MAKS = 25.0
INTRO_MAKS_BAWAAN = 29.5

# Pemetaan suara -> edge-tts. Tiga suara dibedakan lewat pitch + rate ArdiNeural
# (F0 terukur: R1 ~110 Hz, R2 ~91 Hz, R3 ~126 Hz).
SUARA = {
    "R1": {"voice": "id-ID-ArdiNeural", "rate": "+0%", "pitch": "+0Hz"},
    "R2": {"voice": "id-ID-ArdiNeural", "rate": "-4%", "pitch": "-25Hz"},
    "R3": {"voice": "id-ID-ArdiNeural", "rate": "+3%", "pitch": "+25Hz"},
}
JEDA_TTS = 0.4
COBA_TTS = 4  # 1 percobaan + 3 ulangan

# Palet salindia TBP-2 + tipografi intro.
LATAR = "#F8FAFC"
TINTA = "#0F172A"
TEAL = "#0F766E"
AMBER = "#B45309"
GARIS = "#E2E8F0"
MUTED = "#475569"
PUTIH = "#FFFFFF"

W, H = 1920, 1080
ANIMASI_DETIK = 0.5
GESER_PX = 12

ANGGOTA = [
    {"kode": "R1", "suara": "R1", "nama": "Dendy Zainal Mutaqien",
     "nim": "250660121068", "peran": "Arsitek dan Integrator"},
    {"kode": "R2", "suara": "R2", "nama": "R. Sangga Buana",
     "nim": "250660121021", "peran": "Penyimpanan dan Pemulihan"},
    {"kode": "R3", "suara": "R3", "nama": "M. Azkal Azkiya",
     "nim": "250660121107", "peran": "Keamanan"},
]

PERINGATAN: list[str] = []
BASIS_AUDIO: list[Path] = []  # [dir naskah, akar proyek, cwd] untuk path "audio" relatif
_akhir_permintaan = 0.0


def cetak_peringatan(pesan):
    PERINGATAN.append(pesan)
    print(f"PERINGATAN: {pesan}")


def cek(syarat, pesan):
    if not syarat:
        raise SystemExit(f"VERIFIKASI GAGAL: {pesan}")


# --------------------------------------------------------------------------
# Utilitas proses & media
# --------------------------------------------------------------------------

def jalankan(cmd, **kw):
    hasil = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    if hasil.returncode != 0:
        raise SystemExit(
            f"perintah gagal ({hasil.returncode}): {' '.join(map(str, cmd))}\n"
            f"{hasil.stderr.strip()[-2000:]}"
        )
    return hasil


def probe_media(path):
    hasil = jalankan([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=codec_type,codec_name,width,height,r_frame_rate,"
        "pix_fmt,sample_rate,channels,bit_rate,duration",
        "-of", "json", str(path),
    ])
    return json.loads(hasil.stdout)


def ringkas_probe(data):
    v = next(s for s in data["streams"] if s["codec_type"] == "video")
    a = next((s for s in data["streams"] if s["codec_type"] == "audio"), None)
    fmt_dur = float(data["format"]["duration"])
    hasil = {
        "durasi": round(fmt_dur, 3),
        "video": {
            "codec": v.get("codec_name"), "lebar": v.get("width"), "tinggi": v.get("height"),
            "fps": v.get("r_frame_rate"), "pix_fmt": v.get("pix_fmt"),
            "durasi": round(float(v.get("duration", fmt_dur)), 3),
        },
        "audio": None,
    }
    if a is not None:
        hasil["audio"] = {
            "codec": a.get("codec_name"), "sr": int(a.get("sample_rate", 0)),
            "kanal": a.get("channels"),
            "kbps": int(a["bit_rate"]) // 1000 if a.get("bit_rate") else None,
            "durasi": round(float(a.get("duration", fmt_dur)), 3),
        }
    return hasil


def durasi_media(path):
    return float(probe_media(path)["format"]["duration"])


def dur_wav(path):
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


def tulis_wav_mono(path, pcm):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm)


def tulis_wav_stereo(path, pcm):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm)


def mono_ke_stereo(pcm_mono):
    a = array.array("h")
    a.frombytes(pcm_mono)
    if sys.byteorder != "little":
        a.byteswap()
    st = array.array("h", [0]) * (2 * len(a))
    st[0::2] = a
    st[1::2] = a
    if sys.byteorder != "little":
        st.byteswap()
    return st.tobytes()


# --------------------------------------------------------------------------
# Langkah 2a: scene cut + waktu segmen
# --------------------------------------------------------------------------

def deteksi_scene(video):
    cache = KERJA / f"scene-{video.stat().st_mtime_ns}-{video.stat().st_size}.json"
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))
    hasil = jalankan([
        "ffmpeg", "-hide_banner", "-nostats", "-loglevel", "error", "-i", str(video), "-an",
        "-vf", f"select='gt(scene,{AMBANG_SCENE})',metadata=print:file=-",
        "-f", "null", "-",
    ])
    potongan = []
    waktu = None
    for baris in hasil.stdout.splitlines():
        baris = baris.strip()
        m = re.search(r"pts_time:([0-9.]+)", baris)
        if m:
            waktu = float(m.group(1))
            continue
        m = re.match(r"lavfi\.scene_score=([0-9.]+)", baris)
        if m and waktu is not None:
            skor = float(m.group(1))
            potongan.append({"waktu": round(waktu, 3), "skor": round(skor, 4),
                             "kuat": skor >= AMBANG_KUAT})
            waktu = None
    if not potongan:
        raise SystemExit(f"deteksi scene cut tidak menemukan potongan pada {video}")
    cache.write_text(json.dumps(potongan), encoding="utf-8")
    return potongan


def _cari_potongan(t, potongan, dipakai):
    terbaik = None
    for i, p in enumerate(potongan):
        if i in dipakai:
            continue
        jarak = abs(p["waktu"] - t)
        if jarak <= CARI_BATAS and (terbaik is None or jarak < terbaik[0]):
            terbaik = (jarak, i)
    return terbaik


def cocokkan_tabel_naskah(potongan):
    """Cocokkan daftar batas naskah dengan potongan scene, urut waktu."""
    dipakai: set[int] = set()
    baris = []
    for t in sorted(BATAS_NASKAH):
        kandidat = _cari_potongan(t, potongan, dipakai)
        if kandidat is None:
            baris.append({"naskah": t, "terdeteksi": None, "selisih": None,
                          "status": "tidak-terdeteksi"})
            cetak_peringatan(
                f"batas naskah {t:.3f} dtk tidak punya scene cut dalam {CARI_BATAS:.0f} dtk; "
                f"waktu naskah dipakai")
            continue
        jarak, i = kandidat
        dipakai.add(i)
        terdeteksi = potongan[i]["waktu"]
        selisih = round(terdeteksi - t, 3)
        if jarak <= TOLERANSI_BATAS:
            status = "cocok"
        else:
            status = "beda"
            cetak_peringatan(
                f"batas naskah {t:.3f} dtk beda {jarak:.3f} dtk (> {TOLERANSI_BATAS} dtk) dari scene cut "
                f"{terdeteksi:.3f} dtk; hasil deteksi dipakai")
        baris.append({"naskah": t, "terdeteksi": terdeteksi, "selisih": selisih,
                      "status": status})
    return baris


def tetapkan_waktu_segmen(segmen, potongan, durasi_video):
    """id segmen -> {mulai, selesai} memakai scene cut bila cocok."""
    batas_unik = []
    for seg in segmen:
        for kunci in ("mulai", "selesai"):
            t = float(seg[kunci])
            if all(abs(t - x) > 1e-6 for x in batas_unik):
                batas_unik.append(t)
    dipakai: set[int] = set()
    peta = {}
    laporan = []
    for t in sorted(batas_unik):
        if abs(t) < 1e-6:
            peta[t] = 0.0
            laporan.append({"naskah": t, "terdeteksi": 0.0, "selisih": 0.0, "status": "awal-video"})
            continue
        if abs(t - durasi_video) <= AKHIR_TOLERANSI:
            peta[t] = round(durasi_video, 3)
            laporan.append({"naskah": t, "terdeteksi": peta[t],
                            "selisih": round(peta[t] - t, 3), "status": "akhir-video"})
            continue
        kandidat = _cari_potongan(t, potongan, dipakai)
        if kandidat is None:
            peta[t] = t
            laporan.append({"naskah": t, "terdeteksi": None, "selisih": None,
                            "status": "tidak-terdeteksi"})
            cetak_peringatan(
                f"batas segmen {t:.3f} dtk tidak punya scene cut dalam {CARI_BATAS:.0f} dtk; "
                f"waktu naskah dipakai")
            continue
        jarak, i = kandidat
        dipakai.add(i)
        terdeteksi = potongan[i]["waktu"]
        selisih = round(terdeteksi - t, 3)
        if jarak <= TOLERANSI_BATAS:
            status = "cocok"
        else:
            status = "beda"
            cetak_peringatan(
                f"batas segmen {t:.3f} dtk beda {jarak:.3f} dtk (> {TOLERANSI_BATAS} dtk) dari scene cut "
                f"{terdeteksi:.3f} dtk; hasil deteksi dipakai")
        peta[t] = terdeteksi
        laporan.append({"naskah": t, "terdeteksi": terdeteksi, "selisih": selisih,
                        "status": status})

    waktu = {}
    for seg in segmen:
        mulai = peta[float(seg["mulai"])]
        selesai = peta[float(seg["selesai"])]
        if selesai <= mulai:
            raise SystemExit(f"segmen {seg['id']}: selesai {selesai} <= mulai {mulai} setelah penyesuaian scene cut")
        waktu[seg["id"]] = {"mulai": round(mulai, 3), "selesai": round(selesai, 3)}
    return waktu, laporan


# --------------------------------------------------------------------------
# TTS edge-tts
# --------------------------------------------------------------------------

def _tunggu_jeda_tts():
    sisa = JEDA_TTS - (time.monotonic() - _akhir_permintaan)
    if sisa > 0:
        time.sleep(sisa)


async def _sintesis_async(teks, suara, tujuan):
    import edge_tts
    kom = edge_tts.Communicate(teks, suara["voice"], rate=suara["rate"], pitch=suara["pitch"])
    await kom.save(str(tujuan))


def sintesis_tts(teks, kode):
    global _akhir_permintaan
    kode = str(kode).strip().upper()
    if kode not in SUARA:
        raise SystemExit(f"kode suara tidak dikenal: {kode!r} (pakai {', '.join(SUARA)})")
    suara = SUARA[kode]
    kunci = hashlib.sha256(
        json.dumps({"suara": suara, "teks": teks}, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()[:24]
    cache = TTS_CACHE / f"{kode}-{kunci}.mp3"
    if cache.exists() and cache.stat().st_size > 1024:
        return cache
    try:
        import edge_tts  # noqa: F401
    except ImportError as e:
        raise SystemExit(
            "edge-tts belum terpasang untuk python ini; jalankan: "
            f"{sys.executable} -m pip install edge-tts ({e})"
        )
    galat = None
    for percobaan in range(1, COBA_TTS + 1):
        _tunggu_jeda_tts()
        sementara = cache.with_name(cache.name + ".part")
        try:
            asyncio.run(_sintesis_async(teks, suara, sementara))
            if not sementara.exists() or sementara.stat().st_size < 1024:
                raise RuntimeError("berkas mp3 kosong")
            sementara.replace(cache)
            return cache
        except Exception as e:  # noqa: BLE001 - semua kegagalan jaringan diulang
            galat = e
            if sementara.exists():
                sementara.unlink()
            print(f"  TTS gagal ({percobaan}/{COBA_TTS}) [{kode}] {teks[:48]!r}: {e}")
            if percobaan < COBA_TTS:
                time.sleep(min(2 ** (percobaan - 1), 8))
        finally:
            _akhir_permintaan = time.monotonic()
    raise SystemExit(f"GAGAL TTS [{kode}] setelah {COBA_TTS} percobaan: {teks[:80]!r}: {galat}")


def mp3_ke_wav(mp3, wav):
    jalankan([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(mp3),
        "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(wav),
    ])


def selesaikan_audio(nilai):
    """Path rekaman: absolut, atau relatif terhadap naskah / akar proyek / cwd."""
    p = Path(str(nilai)).expanduser()
    if p.is_absolute():
        if p.exists():
            return p
        raise SystemExit(f"berkas audio rekaman tidak ada: {p}")
    dicoba = []
    for basis in BASIS_AUDIO:
        q = basis / p
        dicoba.append(str(q))
        if q.exists():
            return q.resolve()
    raise SystemExit(f"berkas audio rekaman tidak ada: {nilai!r}; dicoba: {', '.join(dicoba)}")


def konversi_rekaman(masuk, wav_keluar):
    # Rekaman wav/mp3/m4a/ogg -> 48 kHz mono 16-bit, durasi apa adanya (tanpa time-stretch).
    jalankan([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(masuk),
        "-vn", "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(wav_keluar),
    ])


def siapkan_bagian(daftar, label, kerja_sub):
    """Tiap bagian -> PCM mono 48k + durasi + jeda.

    Field opsional "audio" (path relatif ke naskah/akar proyek atau absolut):
    berkas rekaman wav/mp3/m4a/ogg dipakai apa adanya dan TTS dilewati.
    Tanpa "audio", teks disintesis dengan edge-tts.
    """
    kerja_sub.mkdir(parents=True, exist_ok=True)
    hasil = []
    for i, b in enumerate(daftar):
        kode = str(b.get("suara", "")).strip().upper()
        teks = " ".join(str(b.get("teks") or "").split())
        audio = b.get("audio")
        wav = kerja_sub / f"bagian-{i:02d}.wav"
        if audio is not None and str(audio).strip() != "":
            asal = selesaikan_audio(str(audio).strip())
            konversi_rekaman(asal, wav)
            sumber = "rekaman"
            asal_lapor = str(asal)
        else:
            if not teks:
                cetak_peringatan(f"{label}: bagian {i} teks kosong, dilewati")
                continue
            mp3 = sintesis_tts(teks, kode)
            mp3_ke_wav(mp3, wav)
            sumber = "tts"
            asal_lapor = None
        with wave.open(str(wav), "rb") as w:
            pcm = w.readframes(w.getnframes())
        durasi = len(pcm) / 2 / SR
        if durasi <= 0:
            raise SystemExit(f"{label}: bagian {i} audio kosong ({sumber})")
        hasil.append({
            "indeks": i,
            "pembicara": b.get("pembicara", ""),
            "suara": kode,
            "sumber": sumber,
            "audio": asal_lapor,
            "teks": teks,
            "jeda": float(b.get("jeda", JEDA_DEFAULT)),
            "pcm": pcm,
            "durasi": durasi,
            "mulai": 0.0,
        })
        if sumber == "rekaman":
            print(f"  {label} bagian {i:02d} [rekaman {kode or '-'}] {durasi:.2f} dtk  <- {asal_lapor}")
        else:
            print(f"  {label} bagian {i:02d} [TTS {kode}] {durasi:.2f} dtk")
    if not hasil:
        raise SystemExit(f"{label}: tidak ada bagian berisi teks atau audio")
    return hasil


def rakit_audio(hasil, akhir=True):
    """Gabung bagian: hening awal 0,15 + bagian (jeda di antaranya) + hening akhir 0,35."""
    potong = []
    n_awal = int(round(AWAL_SEGMEN * SR))
    pos = n_awal
    potong.append(bytes(2 * n_awal))
    for i, h in enumerate(hasil):
        h["mulai"] = pos / SR
        potong.append(h["pcm"])
        pos += len(h["pcm"]) // 2
        if i < len(hasil) - 1:
            n = int(round(h["jeda"] * SR))
            potong.append(bytes(2 * n))
            pos += n
    if akhir:
        n = int(round(AKHIR_SEGMEN * SR))
        potong.append(bytes(2 * n))
        pos += n
    return b"".join(potong), pos


# --------------------------------------------------------------------------
# Langkah 2b/2c: segmen
# --------------------------------------------------------------------------

def konversi_stereo(wav_masuk, wav_keluar):
    jalankan([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(wav_masuk),
        "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(wav_keluar),
    ])


def terapkan_atempo(wav_masuk, faktor, wav_keluar):
    jalankan([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(wav_masuk),
        "-af", f"atempo={faktor:.6f}", "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le",
        str(wav_keluar),
    ])


def proses_segmen(seg, w, kerja_seg):
    sid = seg["id"]
    mulai, selesai = float(w["mulai"]), float(w["selesai"])
    jendela = round(selesai - mulai, 3)
    batas = round(jendela - CADANGAN_JENDELA, 3)
    bagian = seg.get("bagian") or []
    if not bagian:
        raise SystemExit(f"segmen {sid}: 'bagian' kosong")
    kerja_seg.mkdir(parents=True, exist_ok=True)
    hasil_bagian = siapkan_bagian(bagian, f"segmen {sid}", kerja_seg)
    ada_rekaman = any(h["sumber"] == "rekaman" for h in hasil_bagian)
    semua_rekaman = all(h["sumber"] == "rekaman" for h in hasil_bagian)
    pcm, n_sampel = rakit_audio(hasil_bagian, True)
    dur_mentah = n_sampel / SR
    wav_mentah = kerja_seg / "mentah.wav"
    wav_stereo = kerja_seg / "stereo.wav"
    tulis_wav_mono(wav_mentah, pcm)

    atempo = 1.0
    dur_audio = dur_mentah
    pesan_gagal = None
    if dur_mentah <= batas:
        konversi_stereo(wav_mentah, wav_stereo)
        dur_audio = dur_wav(wav_stereo)
    elif ada_rekaman:
        pesan_gagal = (
            f"segmen {sid}: durasi audio {dur_mentah:.2f} dtk > batas muat {batas:.2f} dtk "
            f"(jendela {jendela:.2f} dtk) dan segmen berisi rekaman asli; rekaman tidak di-time-stretch "
            f"(tanpa atempo). Persingkat teks TTS atau beri jendela cukup"
        )
    else:
        perlu = dur_mentah / batas
        if perlu > ATEMPO_MAKS + 1e-9:
            pesan_gagal = (
                f"segmen {sid}: durasi audio {dur_mentah:.2f} dtk, jendela {jendela:.2f} dtk "
                f"(batas muat {batas:.2f} dtk) -> perlu atempo {perlu:.3f}x > maksimum {ATEMPO_MAKS:.2f}x; "
                f"teks tidak dipotong, persingkat bagian segmen ini"
            )
        else:
            atempo = min(perlu * 1.0005, ATEMPO_MAKS)
            terapkan_atempo(wav_mentah, atempo, wav_stereo)
            dur_audio = dur_wav(wav_stereo)
            if dur_audio > batas + TOLERANSI_AUDIO:
                atempo = ATEMPO_MAKS
                terapkan_atempo(wav_mentah, atempo, wav_stereo)
                dur_audio = dur_wav(wav_stereo)
            if dur_audio > batas + TOLERANSI_AUDIO:
                pesan_gagal = (
                    f"segmen {sid}: durasi audio {dur_audio:.2f} dtk setelah atempo {atempo:.3f}x masih "
                    f"melebihi batas {batas:.2f} dtk (jendela {jendela:.2f} dtk); teks tidak dipotong"
                )

    muat = pesan_gagal is None
    return {
        "id": sid,
        "pembicara": seg.get("pembicara", ""),
        "mulai_naskah": seg.get("mulai"),
        "selesai_naskah": seg.get("selesai"),
        "mulai": mulai,
        "selesai": selesai,
        "jendela": jendela,
        "batas_muat": batas,
        "target": seg.get("target"),
        "sumber": "rekaman" if semua_rekaman else ("campuran" if ada_rekaman else "tts"),
        "ada_rekaman": ada_rekaman,
        "bagian": [
            {"indeks": h["indeks"], "pembicara": h["pembicara"], "suara": h["suara"],
             "sumber": h["sumber"], "audio": h["audio"],
             "durasi": round(h["durasi"], 3), "mulai": round(h["mulai"], 3),
             "jeda": h["jeda"]}
            for h in hasil_bagian
        ],
        "durasi_mentah": round(dur_mentah, 3),
        "durasi_audio": round(dur_audio, 3),
        "atempo": round(atempo, 4),
        "muat": muat,
        "sisa": round(batas - dur_audio, 3),
        "akhir_audio": round(mulai + dur_audio, 3),
        "selesai_sebelum_batas": (mulai + dur_audio) <= selesai + 1e-6,
        "stereo": str(wav_stereo),
        "pesan_gagal": pesan_gagal,
    }


def cetak_tabel_segmen(daftar):
    print("\nTabel segmen:")
    print(f"{'seg':<5} {'mulai':>8} {'selesai':>8} {'jendela':>8} {'audio':>7} "
          f"{'batas':>8} {'sisa':>7} {'muat':<5} {'atempo':>7}  sumber")
    for h in daftar:
        print(f"{h['id']:<5} {h['mulai']:>8.3f} {h['selesai']:>8.3f} {h['jendela']:>8.2f} "
              f"{h['durasi_audio']:>7.2f} {h['batas_muat']:>8.2f} {h['sisa']:>7.2f} "
              f"{('ya' if h['muat'] else 'TIDAK'):<5} {h['atempo']:>7.3f}  {h['sumber']}")


# --------------------------------------------------------------------------
# Langkah 2d/2e: trek narasi, loudnorm, mux
# --------------------------------------------------------------------------

def _tulis_hening_stereo(w, n_sampel):
    sisa = n_sampel * 4  # 2 kanal x 2 byte
    blok = bytes(1 << 20)
    while sisa > 0:
        n = min(sisa, len(blok))
        w.writeframes(blok[:n])
        sisa -= n


def susun_trek(segmen_hasil, total_detik, keluar):
    """Tempatkan audio tiap segmen tepat di batas mulai; sisanya hening."""
    total_sampel = int(round(total_detik * SR))
    posisi = 0
    with wave.open(str(keluar), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        for h in sorted(segmen_hasil, key=lambda x: x["mulai"]):
            s0 = int(round(h["mulai"] * SR))
            if s0 < posisi:
                raise SystemExit(f"segmen {h['id']} tumpang tindih di sampel {s0} < {posisi}")
            _tulis_hening_stereo(w, s0 - posisi)
            with wave.open(h["stereo"], "rb") as s:
                if (s.getnchannels(), s.getsampwidth(), s.getframerate()) != (2, 2, SR):
                    raise SystemExit(f"audio segmen {h['id']} bukan 48k stereo 16-bit")
                frames = s.getnframes()
                if s0 + frames > total_sampel:
                    raise SystemExit(f"segmen {h['id']} melewati akhir trek ({s0 + frames} > {total_sampel} sampel)")
                while True:
                    blok = s.readframes(SR)
                    if not blok:
                        break
                    w.writeframes(blok)
            posisi = s0 + frames
        if posisi > total_sampel:
            raise SystemExit("segmen melewati akhir trek narasi")
        _tulis_hening_stereo(w, total_sampel - posisi)


def loudnorm(wav_masuk, wav_keluar):
    # Masukan sudah berdurasi tepat (jumlah sampel tetap); tanpa -t karena loudnorm
    # (resample internal 192 kHz) bisa memangkas ~33 ms kalau -t diberikan.
    jalankan([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(wav_masuk),
        "-af", LOUDNORM, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(wav_keluar),
    ])


def mux_dasar_bernada(narasi_wav, keluar):
    jalankan([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(VIDEO_DASAR), "-i", str(narasi_wav),
        "-map", "0:v", "-map", "1:a",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", str(keluar),
    ])


# --------------------------------------------------------------------------
# Langkah 3: klip intro
# --------------------------------------------------------------------------

def font_lewat_fc_match(pola, keluarga):
    hasil = jalankan(["fc-match", "-f", "%{family}\n%{file}", pola]).stdout.splitlines()
    if len(hasil) < 2:
        raise SystemExit(f"fc-match tidak mengembalikan berkas untuk {pola!r}")
    fam, berkas = hasil[0], Path(hasil[1])
    if keluarga.lower() not in fam.lower():
        raise SystemExit(f"font {keluarga!r} tidak terpasang (fc-match {pola!r} -> {fam!r}, {berkas})")
    if not berkas.exists():
        raise SystemExit(f"berkas font tidak ada: {berkas}")
    return berkas


def _font(pola, keluarga, ukuran):
    return ImageFont.truetype(str(font_lewat_fc_match(pola, keluarga)), ukuran)


def _tengah_kapital(font, y_tengah):
    b = font.getbbox("H", anchor="ls")
    return y_tengah - (b[1] + b[3]) / 2.0


def buat_lapisan_intro():
    sans_judul = _font("Noto Sans:bold", "Noto Sans", 96)
    sans_sub = _font("Noto Sans:bold", "Noto Sans", 42)
    sans_nama = _font("Noto Sans:bold", "Noto Sans", 54)
    sans_peran = _font("Noto Sans:bold", "Noto Sans", 32)
    mono_28 = _font("DejaVu Sans Mono", "DejaVu Sans Mono", 28)
    mono_30 = _font("DejaVu Sans Mono", "DejaVu Sans Mono", 30)
    mono_30b = _font("DejaVu Sans Mono:bold", "DejaVu Sans Mono", 30)
    mono_40b = _font("DejaVu Sans Mono:bold", "DejaVu Sans Mono", 40)

    lebar = 1680
    header = Image.new("RGBA", (lebar, 304), (0, 0, 0, 0))
    d = ImageDraw.Draw(header)
    d.text((0, 150), "Gateway Tani", font=sans_judul, fill=TINTA, anchor="ls")
    d.text((4, 218), "TBP-2 - Prototipe dan Pengujian", font=sans_sub, fill=TEAL, anchor="ls")
    d.text((4, 266), "Sistem Operasi - Kelas C - Kelompok 1", font=mono_28, fill=MUTED, anchor="ls")
    d.rectangle([0, 298, lebar - 1, 300], fill=GARIS)

    kartu = []
    for a in ANGGOTA:
        img = Image.new("RGBA", (lebar, 152), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([0, 0, lebar - 1, 151], radius=18, fill=PUTIH, outline=GARIS, width=2)
        d.rounded_rectangle([24, 26, 32, 125], radius=4, fill=TEAL)
        tengah = 76
        d.text((56, _tengah_kapital(mono_40b, tengah)), a["kode"], font=mono_40b, fill=TEAL, anchor="ls")
        x_nama = 176
        d.text((x_nama, _tengah_kapital(sans_nama, tengah)), a["nama"], font=sans_nama, fill=TINTA, anchor="ls")
        teks_nim = f"({a['nim']})"
        lebar_nim = mono_30b.getlength(teks_nim)
        x_nim = x_nama + sans_nama.getlength(a["nama"]) + 26
        d.text((x_nim, _tengah_kapital(mono_30b, tengah)), teks_nim, font=mono_30b, fill=AMBER, anchor="ls")
        x_peran = lebar - 40 - sans_peran.getlength(a["peran"])
        if x_nim + lebar_nim + 28 > x_peran:
            raise SystemExit(f"kartu {a['kode']} tidak muat: nama+NIM bertabrakan dengan peran")
        d.text((lebar - 40, _tengah_kapital(sans_peran, tengah)), a["peran"],
               font=sans_peran, fill=TEAL, anchor="rs")
        kartu.append(img)

    footer = Image.new("RGBA", (lebar, 112), (0, 0, 0, 0))
    d = ImageDraw.Draw(footer)
    d.rectangle([0, 0, lebar - 1, 2], fill=GARIS)
    d.text((0, 52), "VM uas-gateway - Debian 12 - 18 Desember 2026", font=mono_30, fill=TINTA, anchor="ls")
    d.text((0, 102), "lima container - TLS 8883 - cgroup v2", font=mono_30, fill=MUTED, anchor="ls")

    return {"header": header, "kartu": kartu, "footer": footer}


def siapkan_intro(intro, kerja_intro):
    bagian = intro.get("bagian") or []
    if not bagian:
        raise SystemExit("intro.bagian kosong")
    kerja_intro.mkdir(parents=True, exist_ok=True)
    hasil = siapkan_bagian(bagian, "intro", kerja_intro)
    pcm_mono, n_mono = rakit_audio(hasil, True)
    dur_audio = n_mono / SR
    maks = float(intro.get("maks", INTRO_MAKS_BAWAAN))
    target = float(intro.get("target", 23.0))
    dur_rencana = dur_audio + INTRO_TAMBAHAN
    if dur_rencana > maks + 1e-9:
        raise SystemExit(
            f"GAGAL intro: durasi audio {dur_audio:.2f} dtk + 1,20 = {dur_rencana:.2f} dtk "
            f"melebihi maksimum {maks:.2f} dtk; persingkat teks intro (tidak dipotong otomatis)"
        )
    n_frame = int(round(dur_rencana * FPS))
    dur_video = n_frame / FPS
    dalam_target = TARGET_VIDEO_MIN - 1e-9 <= dur_video <= TARGET_VIDEO_MAKS + 1e-9
    if not dalam_target:
        cetak_peringatan(
            f"intro: durasi {dur_video:.2f} dtk di luar target {TARGET_VIDEO_MIN:.0f}-{TARGET_VIDEO_MAKS:.0f} dtk "
            f"(target naskah {target:.1f} dtk, maks {maks:.1f} dtk)"
        )

    total_sampel = int(round(dur_video * SR))
    sampel_awal = int(round(INTRO_AUDIO_MULAI * SR))
    sisa = total_sampel - sampel_awal - n_mono
    if sisa < 0:
        raise SystemExit(f"intro: audio {dur_audio:.3f} dtk tidak muat dalam durasi video {dur_video:.3f} dtk")
    pcm_track = bytes(4 * sampel_awal) + mono_ke_stereo(pcm_mono) + bytes(4 * sisa)
    tulis_wav_stereo(kerja_intro / "mentah.wav", pcm_track)
    loudnorm(kerja_intro / "mentah.wav", kerja_intro / "final.wav")
    dur_final = dur_wav(kerja_intro / "final.wav")
    if abs(dur_final - dur_video) > 0.02:
        raise SystemExit(f"intro: audio final {dur_final:.3f} dtk != durasi video {dur_video:.3f} dtk")

    n = len(hasil)
    idx_kartu = []
    for k, a in enumerate(ANGGOTA):
        idx = next((i for i, h in enumerate(hasil) if h["suara"] == a["suara"]), None)
        if idx is None:
            idx = min(k, n - 1)
            cetak_peringatan(
                f"intro: tidak ada bagian bersuara {a['suara']} untuk kartu {a['nama']}; "
                f"kartu memakai bagian {idx}"
            )
        idx_kartu.append(idx)
    if idx_kartu != sorted(idx_kartu):
        cetak_peringatan("intro: urutan suara bagian tidak R1,R2,R3; kartu mengikuti waktu suara masing-masing")
    idx_footer = next((i for i in range(n) if i > max(idx_kartu)), n - 1)
    t_kartu = [INTRO_AUDIO_MULAI + hasil[i]["mulai"] for i in idx_kartu]
    t_footer = INTRO_AUDIO_MULAI + hasil[idx_footer]["mulai"]

    return {
        "bagian": [
            {"indeks": h["indeks"], "suara": h["suara"], "sumber": h["sumber"],
             "audio": h["audio"], "durasi": round(h["durasi"], 3),
             "mulai_audio": round(h["mulai"], 3), "jeda": h["jeda"]}
            for h in hasil
        ],
        "durasi_audio": round(dur_audio, 3),
        "durasi_video": round(dur_video, 3),
        "n_frame": n_frame,
        "target": target,
        "maks": maks,
        "muat": dur_video <= maks + 1e-9,
        "dalam_target": dalam_target,
        "wav": str(kerja_intro / "final.wav"),
        "t_kartu": t_kartu,
        "t_footer": t_footer,
        "kartu": [
            {"kode": a["kode"], "nama": a["nama"], "bagian": idx_kartu[k],
             "mulai": round(t_kartu[k], 3)}
            for k, a in enumerate(ANGGOTA)
        ],
        "footer_mulai": round(t_footer, 3),
    }


def render_intro_video(info, keluar_mp4, kerja_intro):
    lap = buat_lapisan_intro()
    grup = [
        {"img": lap["header"], "x": 120, "y": 0, "t0": 0.0},
        {"img": lap["kartu"][0], "x": 120, "y": 340, "t0": info["t_kartu"][0]},
        {"img": lap["kartu"][1], "x": 120, "y": 514, "t0": info["t_kartu"][1]},
        {"img": lap["kartu"][2], "x": 120, "y": 688, "t0": info["t_kartu"][2]},
        {"img": lap["footer"], "x": 120, "y": 872, "t0": info["t_footer"]},
    ]
    dasar = Image.new("RGB", (W, H), LATAR)
    n_frame = info["n_frame"]
    dur_video = n_frame / FPS
    contoh = sorted({0, min(n_frame - 1, int(info["t_kartu"][0] * FPS) + 7),
                     min(n_frame - 1, int(info["t_kartu"][2] * FPS) + 7), n_frame - 1})
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", info["wav"],
        "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "128k", "-ar", str(SR), "-ac", "2",
        "-movflags", "+faststart", "-t", f"{dur_video:.6f}", str(keluar_mp4),
    ]
    log_path = kerja_intro / "ffmpeg-render.log"
    with open(log_path, "wb") as log:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=log)
        try:
            for i in range(n_frame):
                t = i / FPS
                frame = dasar.copy()
                for g in grup:
                    p = (t - g["t0"]) / ANIMASI_DETIK
                    if p <= 0:
                        continue
                    if p > 1:
                        p = 1.0
                    ease = 1 - (1 - p) ** 3
                    dy = int(round((1 - ease) * GESER_PX))
                    if ease >= 0.999:
                        frame.paste(g["img"], (g["x"], g["y"] + dy), g["img"])
                    else:
                        r, gg, b, a = g["img"].split()
                        a = a.point(lambda v, e=ease: int(v * e + 0.5))
                        lapis = Image.merge("RGBA", (r, gg, b, a))
                        frame.paste(lapis, (g["x"], g["y"] + dy), lapis)
                if i in contoh:
                    frame.save(kerja_intro / f"contoh-{i:04d}.png")
                proc.stdin.write(frame.tobytes())
            proc.stdin.close()
            rc = proc.wait()
        except BrokenPipeError:
            rc = proc.wait()
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
    if rc != 0:
        pesan = log_path.read_text(encoding="utf-8", errors="replace").strip()[-2000:]
        raise SystemExit(f"render intro gagal ({rc}): {pesan}")
    return contoh


# --------------------------------------------------------------------------
# Langkah 4: gabung final
# --------------------------------------------------------------------------

def gabung_final(intro_mp4, dasar_bernada, keluar_mp4, kerja, dasar_durasi, intro_durasi):
    daftar = kerja / "concat-final.txt"
    daftar.write_text(
        f"file '{intro_mp4.resolve()}'\nfile '{dasar_bernada.resolve()}'\n", encoding="utf-8"
    )
    harap = round(intro_durasi + dasar_durasi, 3)
    pesan_akhir = ""
    for mode in ("copy", "aac"):
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", str(daftar),
            "-map", "0:v:0", "-map", "0:a:0",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "copy" if mode == "copy" else "aac",
        ]
        if mode == "aac":
            cmd += ["-b:a", "128k"]
        cmd += ["-movflags", "+faststart", str(keluar_mp4)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            pesan_akhir = f"audio {mode}: {r.stderr.strip()[-400:]}"
            print(f"  concat dengan audio {mode} gagal: {r.stderr.strip()[-300:]}")
            continue
        p = ringkas_probe(probe_media(keluar_mp4))
        if abs(p["durasi"] - harap) <= 0.3 and p["durasi"] <= 720 + 1e-6:
            return p, mode, harap
        pesan_akhir = f"audio {mode}: durasi {p['durasi']:.3f} dtk (harap {harap:.3f}, maks 720)"
        print(f"  concat dengan audio {mode}: {pesan_akhir}; coba cara lain ...")
    raise SystemExit(f"GAGAL: durasi/encoding video final tidak memenuhi syarat ({pesan_akhir})")


# --------------------------------------------------------------------------
# Utama
# --------------------------------------------------------------------------

def ringkas_sumber(hasil_segmen, intro_hasil):
    bag = [b for h in hasil_segmen for b in h["bagian"]]
    intro_bag = intro_hasil["bagian"]
    return {
        "bagian_tts": sum(1 for b in bag + intro_bag if b["sumber"] == "tts"),
        "bagian_rekaman": sum(1 for b in bag + intro_bag if b["sumber"] == "rekaman"),
        "segmen_tts": [h["id"] for h in hasil_segmen if h["sumber"] == "tts"],
        "segmen_rekaman": [h["id"] for h in hasil_segmen if h["sumber"] == "rekaman"],
        "segmen_campuran": [h["id"] for h in hasil_segmen if h["sumber"] == "campuran"],
        "intro_tts": sum(1 for b in intro_bag if b["sumber"] == "tts"),
        "intro_rekaman": sum(1 for b in intro_bag if b["sumber"] == "rekaman"),
    }


def urai_argumen():
    p = argparse.ArgumentParser(description="Bangun dubbing + klip intro video TBP-2 Kelompok 1.")
    p.add_argument("--naskah", type=Path, default=NASKAH_BAWAAN,
                   help="JSON naskah dubbing (bawaan: dokumen/dubbing-tbp2.json)")
    p.add_argument("--keluaran", type=Path, default=DOK,
                   help="direktori keluaran (bawaan: dokumen)")
    return p.parse_args()


def main():
    args = urai_argumen()
    naskah_path = args.naskah.resolve()
    keluaran = args.keluaran.resolve()
    if not naskah_path.exists():
        raise SystemExit(
            f"naskah tidak ada: {naskah_path}\n"
            "Siapkan dokumen/dubbing-tbp2.json atau jalankan dengan --naskah PATH "
            "(contoh uji: --naskah /tmp/dubbing-tbp2/fixture.json --keluaran /tmp/dubbing-tbp2)."
        )
    try:
        naskah = json.loads(naskah_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise SystemExit(f"naskah bukan JSON valid: {naskah_path}: {e}")
    if "segmen" not in naskah or "intro" not in naskah:
        raise SystemExit("naskah harus punya kunci 'intro' dan 'segmen'")
    BASIS_AUDIO[:] = [naskah_path.parent, AKAR, Path.cwd()]
    for alat in ("ffmpeg", "ffprobe", "fc-match"):
        if not shutil.which(alat):
            raise SystemExit(f"alat tidak ada: {alat}")
    if not VIDEO_DASAR.exists():
        raise SystemExit(f"video dasar tidak ada: {VIDEO_DASAR}")

    bawaan = naskah_path == NASKAH_BAWAAN.resolve()
    if bawaan:
        nama = {
            "narasi": "TBP-2_Narasi_Kelompok1.wav",
            "intro": "TBP-2_Intro_Kelompok1.mp4",
            "final": "TBP-2_Video_Final_Kelompok1.mp4",
        }
    else:
        nama = {"narasi": "uji-narasi.wav", "intro": "uji-intro.mp4", "final": "uji-final.mp4"}

    keluaran.mkdir(parents=True, exist_ok=True)
    KERJA.mkdir(parents=True, exist_ok=True)
    kerja = KERJA / "kerja"
    if kerja.exists():
        shutil.rmtree(kerja)
    kerja.mkdir(parents=True)
    TTS_CACHE.mkdir(parents=True, exist_ok=True)

    print(f"Naskah   : {naskah_path}")
    print(f"Keluaran : {keluaran}{'' if bawaan else ' (uji: berkas uji-*; bukan keluaran final)'}")
    durasi_video = durasi_media(VIDEO_DASAR)
    print(f"Video dasar: {VIDEO_DASAR.name} ({durasi_video:.3f} dtk)")

    # Langkah 2a: scene cut + waktu segmen
    print("\n[2a] Deteksi scene cut dan pencocokan batas naskah ...")
    potongan = deteksi_scene(VIDEO_DASAR)
    jumlah_kuat = sum(1 for p in potongan if p["kuat"])
    print(f"  ambang {AMBANG_SCENE}: {len(potongan)} potongan "
          f"({jumlah_kuat} skor >= {AMBANG_KUAT}, sisanya transisi slide)")
    for p in potongan:
        print(f"    {p['waktu']:>8.3f} dtk  skor {p['skor']:.4f}{'  kuat' if p['kuat'] else ''}")
    scene_naskah = cocokkan_tabel_naskah(potongan)
    print("  Batas naskah vs hasil deteksi:")
    for b in scene_naskah:
        if b["terdeteksi"] is None:
            print(f"    {b['naskah']:>8.3f} -> (tidak terdeteksi)")
        else:
            print(f"    {b['naskah']:>8.3f} -> {b['terdeteksi']:>8.3f}  selisih {b['selisih']:+.3f}  {b['status']}")
    segmen = naskah["segmen"]
    if not segmen:
        raise SystemExit("naskah.segmen kosong")
    waktu, scene_segmen = tetapkan_waktu_segmen(segmen, potongan, durasi_video)
    file_waktu = keluaran / "dubbing-tbp2.waktu.json"
    file_waktu.write_text(json.dumps(waktu, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"  Waktu segmen ({len(waktu)} segmen) -> {file_waktu}")
    for sid, w in waktu.items():
        print(f"    {sid}: {w['mulai']:.3f} - {w['selesai']:.3f}")

    # Langkah 2b/2c: segmen
    print("\n[2b/2c] Sintesis TTS dan pengecekan jendela segmen ...")
    hasil_segmen = []
    for seg in segmen:
        print(f"Segmen {seg['id']} ({seg.get('pembicara', '-')}):")
        hasil_segmen.append(proses_segmen(seg, waktu[seg["id"]], kerja / f"seg-{seg['id']}"))
    cetak_tabel_segmen(hasil_segmen)
    gagal = [h for h in hasil_segmen if not h["muat"]]
    if gagal:
        print("\nGAGAL: audio segmen tidak muat dalam jendela - 0,6 dtk (batas atempo 1,12x):")
        for h in gagal:
            print(f"  {h['pesan_gagal']}")
        raise SystemExit(1)

    # Langkah 3 (audio intro dulu supaya gagal cepat kalau kepanjangan)
    print("\n[3] Audio intro ...")
    intro_hasil = siapkan_intro(naskah["intro"], kerja / "intro")
    print(f"  audio {intro_hasil['durasi_audio']:.3f} dtk + 1,2 = {intro_hasil['durasi_video']:.3f} dtk "
          f"(target {intro_hasil['target']} dtk, maks {intro_hasil['maks']} dtk)")

    # Langkah 2d: trek narasi + loudnorm
    print("\n[2d] Menyusun trek narasi 48k stereo ...")
    trek_mentah = kerja / "narasi-mentah.wav"
    susun_trek(hasil_segmen, durasi_video, trek_mentah)
    narasi_wav = keluaran / nama["narasi"]
    loudnorm(trek_mentah, narasi_wav)
    d_narasi = dur_wav(narasi_wav)
    cek(abs(d_narasi - durasi_video) <= 0.01, f"narasi {d_narasi:.3f} dtk != {durasi_video:.3f} dtk")
    print(f"  {narasi_wav} ({d_narasi:.3f} dtk, 48000 Hz stereo, {LOUDNORM})")

    # Langkah 2e: mux ke video dasar tanpa encode ulang video
    print("\n[2e] Mux ke video dasar (video copy, AAC 128k) ...")
    mux_dasar_bernada(narasi_wav, DASAR_BERNADA)
    p_dasar = ringkas_probe(probe_media(DASAR_BERNADA))
    cek(p_dasar["video"]["codec"] == "h264" and p_dasar["video"]["lebar"] == 1920
        and p_dasar["video"]["tinggi"] == 1080, f"video dasar-bernada tidak sesuai: {p_dasar['video']}")
    cek(p_dasar["audio"] and p_dasar["audio"]["codec"] == "aac"
        and p_dasar["audio"]["sr"] == SR and p_dasar["audio"]["kanal"] == 2,
        f"audio dasar-bernada tidak sesuai: {p_dasar['audio']}")
    cek(abs(p_dasar["durasi"] - durasi_video) <= 0.15,
        f"durasi dasar-bernada {p_dasar['durasi']} != {durasi_video}")
    print(f"  {DASAR_BERNADA} ({p_dasar['durasi']:.3f} dtk, video copy h264, audio aac 48k stereo)")

    # Langkah 3: render intro
    print("\n[3] Merender klip intro 1920x1080 30fps ...")
    intro_mp4 = keluaran / nama["intro"]
    contoh = render_intro_video(intro_hasil, intro_mp4, kerja / "intro")
    p_intro = ringkas_probe(probe_media(intro_mp4))
    v_i, a_i = p_intro["video"], p_intro["audio"]
    cek((v_i["codec"], v_i["lebar"], v_i["tinggi"], v_i["fps"], v_i["pix_fmt"])
        == ("h264", 1920, 1080, "30/1", "yuv420p"), f"stream video intro tidak sesuai: {v_i}")
    cek(a_i and (a_i["codec"], a_i["sr"], a_i["kanal"]) == ("aac", SR, 2),
        f"stream audio intro tidak sesuai: {a_i}")
    cek(abs(p_intro["durasi"] - intro_hasil["durasi_video"]) <= 0.1,
        f"durasi intro {p_intro['durasi']:.3f} != rencana {intro_hasil['durasi_video']:.3f}")
    print(f"  {intro_mp4} ({p_intro['durasi']:.3f} dtk; contoh bingkai: "
          f"{', '.join('contoh-%04d.png' % c for c in contoh)} di {kerja / 'intro'})")

    # Langkah 4: gabung final
    print("\n[4] Menggabung intro + video dasar bernada ...")
    final_mp4 = keluaran / nama["final"]
    p_final, mode_audio, harap_final = gabung_final(
        intro_mp4, DASAR_BERNADA, final_mp4, kerja, durasi_video, p_intro["durasi"])
    v_f, a_f = p_final["video"], p_final["audio"]
    cek((v_f["codec"], v_f["lebar"], v_f["tinggi"], v_f["fps"], v_f["pix_fmt"])
        == ("h264", 1920, 1080, "30/1", "yuv420p"), f"stream video final tidak sesuai: {v_f}")
    cek(a_f and (a_f["codec"], a_f["sr"], a_f["kanal"]) == ("aac", SR, 2),
        f"stream audio final tidak sesuai: {a_f}")
    cek(abs(p_final["durasi"] - harap_final) <= 0.3,
        f"durasi final {p_final['durasi']:.3f} != intro + dasar {harap_final:.3f} (toleransi 0,3)")
    cek(p_final["durasi"] <= 720 + 1e-6, f"durasi final {p_final['durasi']:.3f} > 720 dtk")
    cek(abs(a_f["durasi"] - p_final["durasi"]) <= 0.25,
        f"audio final {a_f['durasi']:.3f} dtk terpotong vs video {p_final['durasi']:.3f} dtk")

    # Verifikasi: audio tiap segmen selesai sebelum batas berikutnya
    for h in hasil_segmen:
        cek(h["muat"], f"segmen {h['id']} tidak muat")
        cek(h["mulai"] + h["durasi_audio"] <= h["selesai"] + 1e-6,
            f"audio segmen {h['id']} terpotong melewati batas {h['selesai']:.3f}")

    # Laporan JSON
    sumber_suara = ringkas_sumber(hasil_segmen, intro_hasil)
    laporan = {
        "naskah": str(naskah_path),
        "keluaran": str(keluaran),
        "video_dasar": {"path": str(VIDEO_DASAR), "durasi": round(durasi_video, 3)},
        "sumber_suara": sumber_suara,
        "scene": {
            "ambang": AMBANG_SCENE,
            "ambang_kuat": AMBANG_KUAT,
            "jumlah_potongan": len(potongan),
            "jumlah_kuat": jumlah_kuat,
            "potongan": potongan,
            "batas_naskah": scene_naskah,
            "batas_segmen": scene_segmen,
        },
        "waktu": waktu,
        "segmen": [
            {k: v for k, v in h.items() if k != "stereo"} for h in hasil_segmen
        ],
        "intro": {k: v for k, v in intro_hasil.items() if k != "wav"},
        "narasi": {
            "path": str(narasi_wav), "durasi": round(d_narasi, 3),
            "sr": SR, "kanal": 2, "loudnorm": LOUDNORM,
        },
        "dasar_bernada": {"path": str(DASAR_BERNADA), "probe": p_dasar,
                          "video_copy": True, "audio": "aac 128k"},
        "final": {
            "path": str(final_mp4), "durasi": p_final["durasi"],
            "diharapkan": harap_final, "selisih": round(p_final["durasi"] - harap_final, 3),
            "maks": 720.0, "audio": mode_audio, "probe": p_final,
        },
        "verifikasi": {
            "intro_durasi_dt_rencana": intro_hasil["durasi_video"],
            "intro_durasi_dt_ffprobe": p_intro["durasi"],
            "final_durasi_dt": p_final["durasi"],
            "final_durasi_diharapkan": harap_final,
            "final_durasi_selisih": round(p_final["durasi"] - harap_final, 3),
            "final_di_bawah_720": p_final["durasi"] <= 720,
            "semua_segmen_muat": all(h["muat"] for h in hasil_segmen),
            "semua_audio_selesai_sebelum_batas": all(
                h["mulai"] + h["durasi_audio"] <= h["selesai"] + 1e-6 for h in hasil_segmen),
            "audio_final_tidak_terpotong": abs(a_f["durasi"] - p_final["durasi"]) <= 0.25,
        },
        "peringatan": PERINGATAN,
    }
    file_laporan = keluaran / "dubbing-tbp2.laporan.json"
    file_laporan.write_text(json.dumps(laporan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("\nRingkasan akhir:")
    print(f"  Narasi      : {narasi_wav}  {d_narasi:.3f} dtk  48k stereo  {LOUDNORM}")
    print(f"  Intro       : {intro_mp4}  {p_intro['durasi']:.3f} dtk  "
          f"(audio {intro_hasil['durasi_audio']:.3f} + 1,2; target {intro_hasil['target']} maks {intro_hasil['maks']})")
    print(f"  Dasar+suara : {DASAR_BERNADA}  {p_dasar['durasi']:.3f} dtk (video copy)")
    print(f"  Final       : {final_mp4}  {p_final['durasi']:.3f} dtk "
          f"(intro {p_intro['durasi']:.3f} + dasar {durasi_video:.3f} = {harap_final:.3f}; "
          f"selisih {p_final['durasi'] - harap_final:+.3f}; audio {mode_audio}; maks 720)")
    print(f"  Segmen muat : {sum(1 for h in hasil_segmen if h['muat'])}/{len(hasil_segmen)}; "
          f"semua audio selesai sebelum batas berikutnya: "
          f"{'ya' if laporan['verifikasi']['semua_audio_selesai_sebelum_batas'] else 'TIDAK'}")
    print(f"  Sumber suara: {sumber_suara['bagian_tts']} bagian TTS, {sumber_suara['bagian_rekaman']} bagian rekaman "
          f"(segmen rekaman: {', '.join(sumber_suara['segmen_rekaman']) or '-'}; "
          f"campuran: {', '.join(sumber_suara['segmen_campuran']) or '-'}; "
          f"intro: {sumber_suara['intro_tts']} TTS / {sumber_suara['intro_rekaman']} rekaman)")
    print(f"  Laporan     : {file_laporan}")
    print(f"  Waktu       : {file_waktu}")
    if PERINGATAN:
        print(f"  Peringatan  : {len(PERINGATAN)} (lihat laporan)")
    print("SELESAI")


if __name__ == "__main__":
    main()
