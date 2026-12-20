#!/usr/bin/env python3
"""Lapisan perangkat gateway-tani: node sensor mengirim bacaan lewat MQTT.

Satu thread per node, meniru node lapangan yang mengirim tiap beberapa detik.
Topic: tani/sensor/N01 .. tani/sensor/N12, QoS 1, payload JSON.
Semua data fiktif (sama dengan simulator starter kit).
"""
import json
import os
import random
import threading
import time

import paho.mqtt.client as mqtt

BROKER = os.environ.get("MQTT_HOST", "broker")
PORT = int(os.environ.get("MQTT_PORT", "1883"))
TLS = os.environ.get("MQTT_TLS", "0") == "1"
CA = os.environ.get("MQTT_CA", "/run/secrets/ca_crt")
USER = os.environ.get("MQTT_USER", "sensor")
PASS_FILE = os.environ.get("MQTT_PASS_FILE", "/run/secrets/sensor_pass")
JUMLAH = int(os.environ.get("NODE_COUNT", "12"))
INTERVAL = float(os.environ.get("INTERVAL", "2"))
DURASI = float(os.environ.get("DURASI", "0"))  # 0 = jalan terus
TOPIK = "tani/sensor/{}"


def baca_password():
    try:
        with open(PASS_FILE, encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""


PASSWORD = baca_password()

hitung = {"terkirim": 0, "gagal": 0}
kunci = threading.Lock()
berhenti = threading.Event()


def klien():
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"sensor-{threading.get_ident()}")
    if TLS:
        c.tls_set(ca_certs=CA)
    if USER:
        c.username_pw_set(USER, PASSWORD)
    c.reconnect_delay_set(1, 10)
    c.connect(BROKER, PORT, keepalive=30)
    c.loop_start()
    return c


def node(nomor):
    id_node = f"N{nomor:02d}"
    if nomor <= 12:
        zona = "ABCD"[(nomor - 1) // 3]
    else:
        zona = "ABCD"[(nomor - 13) % 4]
    tanah = random.uniform(35, 60)
    c = klien()
    try:
        while not berhenti.is_set():
            tanah = max(15.0, tanah - random.uniform(0.3, 1.0))
            data = {
                "node": id_node,
                "zona": zona,
                "suhu": round(random.uniform(24, 33), 1),
                "kelembapan_udara": round(random.uniform(55, 90), 1),
                "kelembapan_tanah": round(tanah, 1),
                "cahaya": random.randint(5000, 60000),
                "waktu_node": time.strftime("%Y-%m-%dT%H:%M:%S"),
            }
            info = c.publish(TOPIK.format(id_node), json.dumps(data), qos=1)
            with kunci:
                if info.rc == mqtt.MQTT_ERR_SUCCESS:
                    hitung["terkirim"] += 1
                else:
                    hitung["gagal"] += 1
            time.sleep(INTERVAL)
    finally:
        c.loop_stop()
        c.disconnect()


if __name__ == "__main__":
    print(f"{JUMLAH} node sensor mulai, broker {BROKER}:{PORT} tls={TLS}, interval {INTERVAL}s", flush=True)
    threads = [threading.Thread(target=node, args=(i,), name=f"node-N{i:02d}", daemon=True)
               for i in range(1, JUMLAH + 1)]
    for t in threads:
        t.start()
    if DURASI > 0:
        time.sleep(DURASI)
        berhenti.set()
    else:
        try:
            while True:
                time.sleep(30)
                print(f"terkirim={hitung['terkirim']} gagal={hitung['gagal']}", flush=True)
        except KeyboardInterrupt:
            berhenti.set()
    for t in threads:
        t.join(timeout=5)
    print(f"selesai: terkirim={hitung['terkirim']} gagal={hitung['gagal']}", flush=True)
