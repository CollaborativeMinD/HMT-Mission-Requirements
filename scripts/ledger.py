"""Append exact policy ledgers; never replace a prior observation."""

import hashlib
import sqlite3
from contextlib import closing
from datetime import datetime, timezone

GATE_COLUMNS = ("timestamp", "task", "gate_id", "requirement", "status", "evidence_ref", "evidence_hash_reason")
INV_COLUMNS = ("timestamp", "incident_id", "checkpoint", "observed_state", "causal_evidence", "validation_test", "disposition")


def append(path, table, values):
    columns = {"cumulative_gate_ledger": GATE_COLUMNS, "investigation_log": INV_COLUMNS}[table]
    if len(values) != 6:
        raise ValueError("six values plus generated UTC timestamp required")
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS " + table + " (" + ",".join(c + " TEXT NOT NULL" for c in columns) + ")")
        db.execute("INSERT INTO " + table + " VALUES (?,?,?,?,?,?,?)",
                   (datetime.now(timezone.utc).isoformat(), *values))


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
