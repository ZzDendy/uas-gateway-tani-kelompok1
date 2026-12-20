#!/usr/bin/env python3
"""Pembaca/logger sensor: berlangganan MQTT, lalu menyimpan lewat API.

TBP-2: pesan dikumpulkan (batching) agar satu HTTP POST membawa beberapa
pembacaan. Ini menurunkan overhead HTTP dan jumlah commit SQLite. Buffer
dibatasi agar memori tetap di bawah batas cgroup; kegagalan API dicoba ulang
pada flush berikutnya.
"""
import json
import logging
import os
import signal
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from logging.handlers import RotatingFileHandler

import paho.mqtt.client as mqtt

BROKER = os.environ.get("MQTT_HOST", "broker")
PORT = int(os.environ.get("MQTT_PORT", "1883"))
TLS = os.environ.get("MQTT_TLS", "0") == "1"
CA = os.environ.get("MQTT_CA", "/run/secrets/ca_crt")
USER = os.environ.get("MQTT_USER", "logger")
PASS_FILE = os.environ.get("MQTT_PASS_FILE", "/run/secrets/logger_pass")
URL = os.environ.get("TANI_URL", "http://api:5000/api/sensor/batch")
TOPIK = os.environ.get("MQTT_TOPIC", "tani/sensor/+")
METRICS_PORT = int(os.environ.get("METRICS_PORT", "9100"))
BATCH_SIZE = int(os.environ.get("BATCH_SIZE", "25"))
FLUSH_MS = int(os.environ.get("FLUSH_MS", "1000"))
MAX_BUFFER = int(os.environ.get("MAX_BUFFER", "5000"))
LOG_DIR = os.environ.get("TANI_LOG_DIR", "/tmp")

hitung = {"terima": 0, "simpan": 0, "gagal": 0}
buffer = []
kunci = threading.Lock()
berhenti = threading.Event()
bangun = threading.Event()


def siapkan_log():
    global LOG_DIR
    try:
        os.makedirs(LOG_DIR, exist_ok=True)
    except OSError:
        LOG_DIR = "/tmp"
    log = logging.getLogger("tani.logger")
    log.setLevel(logging.INFO)
    handler = RotatingFileHandler(os.path.join(LOG_DIR, "logger.log"),
                                  maxBytes=262144, backupCount=2)
    handler.setFormatter(logging.Formatter("%(asctime)s %(message)s"))
    log.addHandler(handler)
    return log


LOG = siapkan_log()


def baca_password():
    try:
        with open(PASS_FILE, encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""


class Metrik(BaseHTTPRequestHandler):
    """Penghitung internal untuk pengukuran uji beban (bukan trafik publik)."""

    def do_GET(self):
        with kunci:
            data = dict(hitung, buffer=len(buffer))
        body = json.dumps(data).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass


def layani_metrik():
    ThreadingHTTPServer(("127.0.0.1", METRICS_PORT), Metrik).serve_forever()


def kirim_batch(items):
    data = json.dumps(items).encode("utf-8")
    req = urllib.request.Request(URL, data=data, method="POST",
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=5) as r:
        return r.status


def flush():
    with kunci:
        items = buffer[:]
        buffer.clear()
    if not items:
        return
    try:
        kirim_batch(items)
        with kunci:
            hitung["simpan"] += len(items)
    except (urllib.error.URLError, OSError, ValueError) as e:
        with kunci:
            buffer[:0] = items
            if len(buffer) > MAX_BUFFER:
                buang = len(buffer) - MAX_BUFFER
                del buffer[:buang]
                hitung["gagal"] += buang
        LOG.warning("gagal kirim %d item: %s", len(items), e)
        print(f"gagal kirim {len(items)} item: {e}", flush=True)


def pekerja_flush():
    while not berhenti.is_set():
        bangun.wait(FLUSH_MS / 1000)
        bangun.clear()
        flush()


def on_connect(c, userdata, flags, rc, properties=None):
    print(f"terhubung ke broker rc={rc}, berlangganan {TOPIK}", flush=True)
    if rc == 0:
        c.subscribe(TOPIK, qos=1)
    else:
        LOG.error("koneksi broker gagal rc=%s", rc)


def on_message(c, userdata, msg):
    try:
        payload = json.loads(msg.payload)
    except ValueError:
        with kunci:
            hitung["gagal"] += 1
        return
    with kunci:
        hitung["terima"] += 1
        buffer.append(payload)
        penuh = len(buffer) >= BATCH_SIZE
    if penuh:
        bangun.set()


def berhenti_rapi(*_):
    berhenti.set()
    bangun.set()
    flush()
    try:
        klien.disconnect()
    except Exception:
        pass


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, berhenti_rapi)
    signal.signal(signal.SIGINT, berhenti_rapi)
    threading.Thread(target=layani_metrik, daemon=True).start()
    threading.Thread(target=pekerja_flush, daemon=True).start()

    klien = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="logger-gateway")
    klien.on_connect = on_connect
    klien.on_message = on_message
    if TLS:
        klien.tls_set(ca_certs=CA)
    password = baca_password()
    if USER:
        klien.username_pw_set(USER, password)
    klien.reconnect_delay_set(1, 10)
    print(f"logger siap: {BROKER}:{PORT} tls={TLS} -> {URL} batch={BATCH_SIZE}/{FLUSH_MS}ms", flush=True)
    klien.connect(BROKER, PORT, keepalive=30)
    klien.loop_forever()
