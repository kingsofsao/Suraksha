import json
import sqlite3

from app.models import EmailRecord


def row_to_record(row: sqlite3.Row) -> EmailRecord:
    d = dict(row)
    d["reasons"] = json.loads(d["reasons"])
    d["indicators"] = json.loads(d["indicators"])
    return EmailRecord(**d)
