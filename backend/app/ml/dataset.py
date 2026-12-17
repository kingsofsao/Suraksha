"""Pluggable dataset loader. The bundled CSV is synthetic; a real public
dataset (Enron/SpamAssassin-shaped, licensing permitting) can be dropped in
later as long as it has the same text,label,urgency columns."""
import csv
from collections import Counter

REQUIRED_COLUMNS = {"text", "label", "urgency"}


class DatasetError(ValueError):
    pass


def load_dataset(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None or not REQUIRED_COLUMNS.issubset(set(reader.fieldnames)):
            missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
            raise DatasetError(f"Dataset is missing required column(s): {sorted(missing)}")
        rows = [
            {"text": row["text"], "label": row["label"], "urgency": row["urgency"]}
            for row in reader
        ]

    for column in ("label", "urgency"):
        counts = Counter(r[column] for r in rows)
        for value, count in counts.items():
            if count < 2:
                raise DatasetError(
                    f"Column '{column}' has only {count} example(s) for value '{value}'; "
                    "need at least 2 per class to train/evaluate."
                )
    return rows
