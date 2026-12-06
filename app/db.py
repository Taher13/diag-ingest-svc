import json
import sqlite3
from contextlib import closing
from datetime import UTC, datetime

SCHEMA = """
CREATE TABLE IF NOT EXISTS captures (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vin TEXT NOT NULL,
    ecu TEXT NOT NULL,
    captured_at TEXT NOT NULL,
    received_at TEXT NOT NULL,
    signals TEXT NOT NULL,
    dtcs TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS dtc_catalog (
    code TEXT PRIMARY KEY,
    system TEXT NOT NULL,
    description TEXT NOT NULL
);
"""

DTC_SEED = [
    ("P0A80", "hv-battery", "Replace hybrid/EV battery pack"),
    ("P0AA6", "hv-battery", "HV system isolation fault"),
    ("U0100", "network", "Lost communication with powertrain controller"),
    ("B1325", "body", "Control module voltage out of range"),
    ("C0035", "chassis", "Left front wheel speed sensor circuit"),
]


class Database:
    def __init__(self, path: str):
        self.path = path
        with closing(self._connect()) as conn, conn:
            conn.executescript(SCHEMA)
            conn.executemany("INSERT OR IGNORE INTO dtc_catalog VALUES (?, ?, ?)", DTC_SEED)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def add_capture(self, vin: str, ecu: str, captured_at: str, signals: dict, dtcs: list) -> dict:
        received = datetime.now(UTC).isoformat(timespec="seconds")
        with closing(self._connect()) as conn, conn:
            cur = conn.execute(
                "INSERT INTO captures (vin, ecu, captured_at, received_at, signals, dtcs) VALUES (?, ?, ?, ?, ?, ?)",
                (vin, ecu, captured_at, received, json.dumps(signals), json.dumps(dtcs)),
            )
            capture_id = cur.lastrowid
        return self.get_capture(capture_id)

    def get_capture(self, capture_id: int) -> dict | None:
        with closing(self._connect()) as conn:
            row = conn.execute("SELECT * FROM captures WHERE id = ?", (capture_id,)).fetchone()
        return _capture(row) if row else None

    def list_captures(self, vin: str) -> list[dict]:
        with closing(self._connect()) as conn:
            rows = conn.execute("SELECT * FROM captures WHERE vin = ? ORDER BY id", (vin,)).fetchall()
        return [_capture(r) for r in rows]

    def get_dtc(self, code: str) -> dict | None:
        with closing(self._connect()) as conn:
            row = conn.execute("SELECT * FROM dtc_catalog WHERE code = ?", (code,)).fetchone()
        return dict(row) if row else None


def _capture(row: sqlite3.Row) -> dict:
    d = dict(row)
    d["signals"] = json.loads(d["signals"])
    d["dtcs"] = json.loads(d["dtcs"])
    return d
