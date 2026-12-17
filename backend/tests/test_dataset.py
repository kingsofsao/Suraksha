import os

import pytest

from app.ml.dataset import load_dataset, DatasetError

DATASET_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "sample_training_data.csv")


def test_load_dataset_returns_rows_with_required_keys():
    rows = load_dataset(DATASET_PATH)
    assert len(rows) >= 80
    assert set(rows[0].keys()) == {"text", "label", "urgency"}


def test_load_dataset_raises_on_missing_column(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("text,label\nhello,Safe\nworld,Spam\n", encoding="utf-8")
    with pytest.raises(DatasetError):
        load_dataset(str(path))


def test_load_dataset_raises_on_single_example_class(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text(
        "text,label,urgency\n"
        "a,Safe,Normal\nb,Safe,Normal\nc,Spam,Normal\nd,Spam,Normal\ne,Phishing,Critical\n",
        encoding="utf-8",
    )
    with pytest.raises(DatasetError):
        load_dataset(str(path))
