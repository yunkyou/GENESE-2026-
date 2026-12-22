import json
import time

import bcrypt
from flask import Blueprint, Response, current_app, jsonify, request, session, stream_with_context
from sqlalchemy import select

from app import db, limiter
from app.models import Analyst, AuditLog
from app.routes.voter import fail, body, end_session
from app.services.cleaning import hash_password
from app.services.voting import results, audit_chain

# Analyst endpoints
bp = Blueprint("analyst", __name__, url_prefix="/api/analyst")
DUMMY_HASH = hash_password("timing-equaliser")


# Save an event to the audit log
def log(event):
    """System and analyst events only. Never log individual votes."""
    db.session.add(AuditLog(event_type=event, actor_role="analyst"))
    db.session.commit()


# Everything except login needs an analyst session
@bp.before_request
def require_analyst():
    if request.endpoint != "analyst.login" and session.get("role") != "analyst":
        return fail("Analyst login required.", 401)


# Check ID and password. The error never says which one was wrong.
@bp.post("/login")
@limiter.limit(lambda: current_app.config["ANALYST_LOGIN_LIMIT"])
# Second limit per analyst ID, so changing address does not allow more guesses
@limiter.limit("10 per minute", key_func=lambda: str(body().get("analyst_id", "")).upper())
def login():
    data = body()
    analyst_id = str(data.get("analyst_id", "")).strip()
    password = str(data.get("password", "")).encode()[:72]
    analyst = None
    analyst_id = analyst_id.upper()
    if len(analyst_id) == 8 and analyst_id.isalnum():
        analyst = db.session.scalar(select(Analyst).where(Analyst.analyst_id == analyst_id, Analyst.is_active.is_(True)))
    stored = analyst.password_hash if analyst else DUMMY_HASH
    if not bcrypt.checkpw(password, stored.encode()) or analyst is None:
        log("analyst_login_failed")
        return fail("Wrong analyst ID or password.", 401)
    end_session()
    session.permanent = True
    session.update(role="analyst", analyst_pk=analyst.id)
    name = analyst.name
    log("analyst_login")
    return jsonify(status="success", name=name)


# Current totals only, never individual votes
@bp.get("/results")
def get_results():
    return jsonify(results())


# Live results pushed to the dashboard (Server-Sent Events)
@bp.get("/stream")
def stream():
    interval = current_app.config["SSE_INTERVAL"]

    def events():
        last = None
        for _ in range(60):  # then the browser's EventSource reconnects and is re-checked
            data = json.dumps(results())
            db.session.remove()  # release the connection and see new commits next time
            yield f"data: {data}\n\n" if data != last else ": keep-alive\n\n"
            last = data
            time.sleep(interval)

    return Response(stream_with_context(events()), mimetype="text/event-stream",
                    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


# Run the tamper check
@bp.get("/audit")
def audit():
    report = audit_chain()
    log("audit_passed" if report["intact"] else "audit_failed")
    return jsonify(report)


# The latest 100 events
@bp.get("/audit-logs")
def audit_logs():
    rows = db.session.scalars(select(AuditLog).order_by(AuditLog.id.desc()).limit(100))
    return jsonify(logs=[{"event": r.event_type, "role": r.actor_role,
                          "at": r.created_at.isoformat()} for r in rows])
