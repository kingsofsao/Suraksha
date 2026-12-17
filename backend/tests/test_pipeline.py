import pytest

from app.engine.pipeline import EmptyMessageError
from app.models import IngestedMessage


def _msg(body="Let's catch up tomorrow about the project.", subject="Hi"):
    return IngestedMessage(source="manual", sender="a@b.com", subject=subject, body=body, received_at="2026-12-17T10:00:00Z")


def test_process_inserts_one_row_and_returns_id(pipeline):
    email_id = pipeline.process(_msg())
    assert isinstance(email_id, int)
    count = pipeline.conn.execute("SELECT COUNT(*) AS c FROM emails").fetchone()["c"]
    assert count == 1


def test_process_stores_all_pipeline_outputs(pipeline):
    email_id = pipeline.process(_msg())
    row = pipeline.conn.execute("SELECT * FROM emails WHERE id = ?", (email_id,)).fetchone()
    assert row["label"]
    assert row["urgency"]
    assert row["risk_score"] is not None
    assert row["notification_action"]


def test_process_raises_on_empty_body(pipeline):
    with pytest.raises(EmptyMessageError):
        pipeline.process(_msg(body="   "))
    count = pipeline.conn.execute("SELECT COUNT(*) AS c FROM emails").fetchone()["c"]
    assert count == 0
