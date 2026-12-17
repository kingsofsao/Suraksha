from fastapi import APIRouter, Depends, HTTPException, Request

from app.engine.pipeline import EmptyMessageError
from app.ingestion.manual import ManualAdapter
from app.ingestion.sample import SampleAdapter
from app.models import ManualEmailIn, EmailRecord, FeedbackIn
from app.security import rate_limit
from app.serializers import row_to_record

router = APIRouter(prefix="/api/emails", tags=["emails"])


@router.post("", status_code=201, dependencies=[Depends(rate_limit)])
def submit_email(payload: ManualEmailIn, request: Request):
    pipeline = request.app.state.pipeline
    try:
        [message] = ManualAdapter(payload.sender, payload.subject, payload.body).fetch()
        email_id = pipeline.process(message)
    except EmptyMessageError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    row = pipeline.conn.execute("SELECT * FROM emails WHERE id = ?", (email_id,)).fetchone()
    return row_to_record(row)


@router.post("/sample", status_code=201)
def submit_sample_emails(request: Request):
    pipeline = request.app.state.pipeline
    created = []
    for message in SampleAdapter().fetch():
        try:
            email_id = pipeline.process(message)
        except EmptyMessageError:
            continue
        row = pipeline.conn.execute("SELECT * FROM emails WHERE id = ?", (email_id,)).fetchone()
        created.append(row_to_record(row))
    return created


@router.get("", response_model=list[EmailRecord])
def list_emails(
    request: Request,
    label: str | None = None,
    urgency: str | None = None,
    search: str | None = None,
    limit: int = 100,
):
    conn = request.app.state.pipeline.conn
    query = "SELECT * FROM emails WHERE 1=1"
    params: list = []
    if label:
        query += " AND label = ?"
        params.append(label)
    if urgency:
        query += " AND urgency = ?"
        params.append(urgency)
    if search:
        query += " AND (sender LIKE ? OR subject LIKE ?)"
        like = f"%{search}%"
        params.extend([like, like])
    query += " ORDER BY id DESC LIMIT ?"
    params.append(limit)
    rows = conn.execute(query, params).fetchall()
    return [row_to_record(r) for r in rows]


@router.get("/{email_id}", response_model=EmailRecord)
def get_email(email_id: int, request: Request):
    conn = request.app.state.pipeline.conn
    row = conn.execute("SELECT * FROM emails WHERE id = ?", (email_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Email not found")
    return row_to_record(row)


@router.post("/{email_id}/feedback", response_model=EmailRecord)
def submit_feedback(email_id: int, payload: FeedbackIn, request: Request):
    conn = request.app.state.pipeline.conn
    row = conn.execute("SELECT * FROM emails WHERE id = ?", (email_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Email not found")
    note = payload.correct_label or payload.note or "reviewed"
    conn.execute("UPDATE emails SET user_feedback = ? WHERE id = ?", (note, email_id))
    conn.commit()
    row = conn.execute("SELECT * FROM emails WHERE id = ?", (email_id,)).fetchone()
    return row_to_record(row)
