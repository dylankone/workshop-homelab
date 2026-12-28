#!/usr/bin/env python3
"""Real-time Solar & Battery dashboard server for CM3588 (Solarman V5 + SQLite)."""

from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import socket
import sqlite3
import struct
import threading
import time
from urllib.parse import parse_qs, urlparse

LOGGER_IP = os.environ.get("SOLAR_LOGGER_IP", "192.168.x.x")
LOGGER_PORT = int(os.environ.get("SOLAR_LOGGER_PORT", "8899"))
LOGGER_SERIAL = int(os.environ.get("SOLAR_LOGGER_SERIAL", "0"))
MODBUS_SLAVE = int(os.environ.get("SOLAR_SLAVE_ID", "1"))
HTTP_PORT = int(os.environ.get("SOLAR_HTTP_PORT", "8090"))
POLL_INTERVAL_SEC = 5
HISTORY_INTERVAL_SEC = 30
RETENTION_DAYS = 30

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "solar.db")
INDEX_PATH = os.path.join(BASE_DIR, "index.html")

MODE_MAP = {
    0: "Power On",
    1: "Standby",
    2: "Initializing",
    3: "Soft Start",
    4: "AC Bypass / Line",
    5: "Inverter / Battery",
    6: "Fault",
}

CHARGE_STATE_MAP = {
    0: "Idle / Off",
    1: "Bulk Charge",
    2: "Constant Voltage",
    3: "Equalization",
    4: "Float Charge",
    5: "MPPT",
    6: "AC Charge",
}


def s16(val: int) -> int:
    return val - 65536 if val >= 32768 else val


def crc16_modbus(data: bytes) -> bytes:
    crc = 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if (crc & 1) else (crc >> 1)
    return struct.pack("<H", crc)


def build_v5_frame(serial: int, seq: int, modbus_pdu: bytes) -> bytes:
    rtu = modbus_pdu + crc16_modbus(modbus_pdu)
    payload = struct.pack("<BHIII", 0x02, 0x0000, 0, 0, 0) + rtu
    header = struct.pack("<BHHBBI", 0xA5, len(payload), 0x4510, seq & 0xFF, 0x00, serial)
    csum = sum(header[1:] + payload) & 0xFF
    return header + payload + bytes([csum, 0x15])


def read_solarman_holding(ip: str, port: int, serial: int, slave: int, start: int, count: int, seq: int):
    pdu = struct.pack(">BBHH", slave, 0x03, start, count)
    frame = build_v5_frame(serial, seq, pdu)
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(4.0)
    try:
        sock.connect((ip, port))
        sock.sendall(frame)
        resp = sock.recv(1024)
    finally:
        sock.close()

    if len(resp) < 30 or resp[0] != 0xA5 or resp[-1] != 0x15:
        raise ValueError(f"Invalid Solarman V5 frame (len={len(resp)})")
    mb = resp[25:-2]
    if len(mb) < 5 or mb[1] != 0x03:
        raise ValueError(f"Unexpected Modbus response: {mb.hex()}")
    nbytes = mb[2]
    if nbytes != count * 2 or len(mb) < 3 + nbytes:
        raise ValueError(f"Unexpected Modbus byte count: {nbytes}")
    return struct.unpack(f">{count}H", mb[3 : 3 + nbytes])


def init_db() -> None:
    os.makedirs(DATA_DIR, exist_ok=True)
    with closing(sqlite3.connect(DB_PATH)) as conn:
        with conn:
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS samples (
                    ts INTEGER PRIMARY KEY,
                    pv_w REAL,
                    load_w REAL,
                    batt_v REAL,
                    batt_a REAL,
                    batt_soc REAL,
                    ac_in_v REAL,
                    ac_in_va REAL,
                    charge_w REAL,
                    temp_inv REAL,
                    today_pv_kwh REAL,
                    today_load_kwh REAL
                )
                """
            )


def save_sample(inv: dict) -> None:
    now = int(time.time())
    cutoff = now - RETENTION_DAYS * 86400
    with closing(sqlite3.connect(DB_PATH)) as conn:
        with conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO samples (
                    ts, pv_w, load_w, batt_v, batt_a, batt_soc,
                    ac_in_v, ac_in_va, charge_w, temp_inv, today_pv_kwh, today_load_kwh
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    now,
                    inv["pv_power"],
                    inv["load_watts"],
                    inv["batt_voltage"],
                    inv["batt_current"],
                    inv["batt_soc"],
                    inv["ac_in_voltage"],
                    inv["ac_in_va"],
                    inv["charge_power"],
                    inv["temp_inv"],
                    inv["today_pv_kwh"],
                    inv["today_load_kwh"],
                ),
            )
            conn.execute("DELETE FROM samples WHERE ts < ?", (cutoff,))


def query_history(hours: int) -> list:
    since = int(time.time()) - hours * 3600
    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM samples WHERE ts >= ? ORDER BY ts ASC", (since,)
        ).fetchall()
    items = [dict(r) for r in rows]
    max_pts = 500
    if len(items) > max_pts:
        step = len(items) / max_pts
        items = [items[int(i * step)] for i in range(max_pts)]
    return items


class State:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.online = False
        self.updated_at = 0
        self.last_error = None
        self.inverter = {}

    def snapshot(self) -> dict:
        with self.lock:
            return {
                "online": self.online,
                "updated_at": self.updated_at,
                "age_sec": round(time.time() - self.updated_at, 1) if self.updated_at else None,
                "logger": {
                    "ip": LOGGER_IP,
                    "port": LOGGER_PORT,
                    "serial": LOGGER_SERIAL,
                },
                "inverter": dict(self.inverter),
                "battery_bank": {
                    "pack_count": 4,
                    "pack_model": "Humsienk 5kWh 48V 100Ah",
                    "nominal_kwh": 20.0,
                    "mode": "voltage-only",
                    "bms_connected": False,
                    "packs": [],
                },
                "error": self.last_error,
            }


STATE = State()


def poll_once(seq_base: int) -> dict:
    b1 = read_solarman_holding(LOGGER_IP, LOGGER_PORT, LOGGER_SERIAL, MODBUS_SLAVE, 0x0100, 16, seq_base)
    b2 = read_solarman_holding(LOGGER_IP, LOGGER_PORT, LOGGER_SERIAL, MODBUS_SLAVE, 0x0210, 22, seq_base + 1)
    b3 = read_solarman_holding(LOGGER_IP, LOGGER_PORT, LOGGER_SERIAL, MODBUS_SLAVE, 0xF02D, 4, seq_base + 2)

    batt_v = round(b1[1] * 0.1, 1)
    batt_a = round(s16(b1[2]) * 0.1, 1)
    ac_in_v = round(b2[3] * 0.1, 1)
    ac_in_a = round(b2[4] * 0.1, 1)
    mode_code = b2[0]
    charge_state = b1[11]

    return {
        "batt_soc": b1[0],
        "batt_voltage": batt_v,
        "batt_current": batt_a,
        "batt_watts": round(batt_v * batt_a, 1),
        "pv_voltage": round(b1[7] * 0.1, 1),
        "pv_current": round(b1[8] * 0.1, 1),
        "pv_power": b1[9],
        "charge_state": charge_state,
        "charge_state_name": CHARGE_STATE_MAP.get(charge_state, f"State {charge_state}"),
        "charge_power": b1[14],
        "mode_code": mode_code,
        "mode_name": MODE_MAP.get(mode_code, f"Mode {mode_code}"),
        "bus_voltage": round(b2[2] * 0.1, 1),
        "ac_in_voltage": ac_in_v,
        "ac_in_current": ac_in_a,
        "ac_in_va": round(ac_in_v * ac_in_a, 1),
        "ac_in_freq": round(b2[5] * 0.01, 2),
        "ac_out_voltage": round(b2[6] * 0.1, 1),
        "ac_out_current": round(b2[7] * 0.1, 1),
        "ac_out_freq": round(b2[8] * 0.01, 2),
        "load_current": round(b2[9] * 0.1, 1),
        "load_watts": b2[11],
        "load_va": b2[12],
        "load_pct": b2[15],
        "temp_dcdc": round(s16(b2[16]) * 0.1, 1),
        "temp_inv": round(s16(b2[17]) * 0.1, 1),
        "temp_3": round(s16(b2[18]) * 0.1, 1),
        "temp_4": round(s16(b2[19]) * 0.1, 1),
        "today_batt_charge_ah": b3[0],
        "today_batt_discharge_ah": b3[1],
        "today_pv_kwh": round(b3[2] * 0.1, 1),
        "today_load_kwh": round(b3[3] * 0.1, 1),
    }


def poller_loop() -> None:
    seq = 1
    last_saved = 0.0
    while True:
        try:
            inv = poll_once(seq)
            now = time.time()
            with STATE.lock:
                STATE.online = True
                STATE.updated_at = int(now)
                STATE.last_error = None
                STATE.inverter = inv
            if now - last_saved >= HISTORY_INTERVAL_SEC:
                save_sample(inv)
                last_saved = now
        except Exception as exc:
            with STATE.lock:
                STATE.online = False
                STATE.last_error = str(exc)
        seq = (seq + 3) % 250 + 1
        time.sleep(POLL_INTERVAL_SEC)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def send_json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            with open(INDEX_PATH, "rb") as f:
                body = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif parsed.path == "/api/live":
            self.send_json(STATE.snapshot())
        elif parsed.path == "/api/history":
            qs = parse_qs(parsed.query)
            try:
                hours = max(1, min(168, int(qs.get("hours", ["6"])[0])))
            except ValueError:
                hours = 6
            self.send_json({"hours": hours, "samples": query_history(hours)})
        else:
            self.send_json({"error": "Not found"}, status=404)


def main() -> None:
    init_db()
    t = threading.Thread(target=poller_loop, daemon=True)
    t.start()
    ThreadingHTTPServer.daemon_threads = True
    server = ThreadingHTTPServer(("0.0.0.0", HTTP_PORT), Handler)
    print(f"Solar Dashboard listening on 0.0.0.0:{HTTP_PORT}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
