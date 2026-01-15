# app/main.py
from fastapi import FastAPI, Request, Header, HTTPException
from pydantic import BaseModel, Field , constr
from typing import Annotated
import hmac, hashlib, time
from uuid import uuid4
from datetime import datetime

from app.config import WEBHOOK_SECRET
from app.models import init_db, get_db
from app.storage import insert_message, fetch_messages, stats
from app.logging_utils import log_request
from app.metrics import inc_http, inc_webhook, render_metrics

app = FastAPI()
init_db()

class Webhook(BaseModel):
    message_id: constr(min_length=1)
    from_: Annotated[str, Field(pattern=r"^\+\d+$", alias="from")]
    to: constr(pattern=r"^\+\d+$")
    ts: constr(pattern=r".*Z$")
    text: str | None = None

@app.middleware("http")
async def logger(request: Request, call_next):
    start = time.time()
    req_id = str(uuid4())
    response = await call_next(request)
    latency = int((time.time() - start) * 1000)
    inc_http(request.url.path, response.status_code)
    log_request({
        "ts": datetime.utcnow().isoformat()+"Z",
        "level": "INFO",
        "request_id": req_id,
        "method": request.method,
        "path": request.url.path,
        "status": response.status_code,
        "latency_ms": latency
    })
    return response

@app.get("/health/live")
def live():
    return {"status": "alive"}

@app.get("/health/ready")
def ready():
    if not WEBHOOK_SECRET:
        raise HTTPException(503)
    try:
        get_db()
        return {"status": "ready"}
    except:
        raise HTTPException(503)

@app.post("/webhook")
async def webhook(request: Request, x_signature: str = Header(None)):
    raw = await request.body()
    if not x_signature or not WEBHOOK_SECRET:
        inc_webhook("invalid_signature")
        raise HTTPException(401, detail="invalid signature")

    expected = hmac.new(
        WEBHOOK_SECRET.encode(),
        raw,
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(expected, x_signature):
        inc_webhook("invalid_signature")
        raise HTTPException(401, detail="invalid signature")

    payload = Webhook.model_validate_json(raw)
    result = insert_message(payload.model_dump(by_alias=True))
    inc_webhook(result)
    return {"status": "ok"}

@app.get("/messages")
def messages(limit: int = 50, offset: int = 0, from_: str = None, since: str = None, q: str = None):
    rows, total = fetch_messages(limit, offset, from_, since, q)
    return {
        "data": [dict(r) for r in rows],
        "total": total,
        "limit": limit,
        "offset": offset
    }

@app.get("/stats")
def get_stats():
    total, senders, first, last = stats()
    return {
        "total_messages": total,
        "senders_count": len(senders),
        "messages_per_sender": [{"from": s[0], "count": s[1]} for s in senders],
        "first_message_ts": first,
        "last_message_ts": last
    }

@app.get("/metrics")
def metrics():
    return render_metrics()
