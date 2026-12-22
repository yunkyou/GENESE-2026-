from flask import Blueprint, current_app, jsonify, request, session
from sqlalchemy import select

from app import db, limiter
from app.models import Voter
from app.services.cleaning import PROVINCES, PARTIES, normalise_id, hash_voter_id
from app.services.voting import cast_vote, AlreadyVoted

# Voter endpoints
bp = Blueprint("voter", __name__, url_prefix="/api")


# Standard error reply
def fail(message, code):
    return jsonify(status="error", message=message), code


# The province this voting terminal is in
def terminal_province():
    return session.get("terminal") or current_app.config["DEFAULT_PROVINCE"]


def end_session():
    """Log out but remember which province this terminal is in."""
    terminal = session.get("terminal")
    session.clear()
    if terminal:
        session["terminal"] = terminal


# Read the JSON sent by the page
def body():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


# Analysts may not use the voter side
@bp.before_request
def block_analysts():
    if session.get("role") == "analyst" and request.endpoint != "voter.logout":
        return fail("Analysts cannot use the voter portal.", 403)


# Tell the page which province this terminal is in
@bp.get("/terminal")
def get_terminal():
    return jsonify(province=terminal_province(), provinces=PROVINCES)


# Change the terminal's province (needs the PIN)
@bp.post("/terminal")
# One shared limit for PIN guesses, whatever the address
@limiter.limit("10 per minute", key_func=lambda: "terminal-pin")
def set_terminal():
    data = body()
    if str(data.get("pin", "")) != current_app.config["TERMINAL_PIN"]:
        return fail("Wrong terminal PIN.", 403)
    if data.get("province") not in PROVINCES:
        return fail("Unknown province.", 400)
    end_session()
    session["terminal"] = data["province"]
    return jsonify(status="success", province=data["province"])


# Check the voter is registered, has not voted and is in the right province
@bp.post("/voter/login")
@limiter.limit(lambda: current_app.config["VOTER_LOGIN_LIMIT"])
def login():
    end_session()
    id_number = normalise_id(body().get("id_number", ""), 13)
    if len(str(body().get("id_number", "")).replace(" ", "")) != 13 or not id_number:
        return fail("Enter your 13-digit ID number.", 400)
    digest = hash_voter_id(id_number, current_app.config["VOTER_HASH_KEY"])
    voter = db.session.scalar(select(Voter).where(Voter.voter_hash == digest, Voter.is_active.is_(True)))
    if voter is None:
        return fail("You are not registered to vote.", 404)
    if voter.has_voted:
        return fail("You have already voted.", 409)
    if voter.province != terminal_province():
        return fail(f"You are registered in {voter.province}. Please vote at a {voter.province} terminal.", 403)
    session.permanent = True
    session.update(role="voter", voter_pk=voter.id, province=voter.province)
    return jsonify(status="success", province=voter.province, parties=PARTIES)


# Is a voter logged in?
@bp.get("/voter/session")
def current():
    if session.get("role") != "voter":
        return fail("Please log in.", 401)
    return jsonify(status="success", province=session["province"], parties=PARTIES)


# Record one vote, then log the voter out
@bp.post("/voter/vote")
def vote():
    if session.get("role") != "voter":
        return fail("Please log in.", 401)
    if session["province"] != terminal_province():
        end_session()
        return fail("This terminal is in a different province.", 403)
    party = body().get("party")
    if party not in PARTIES:
        return fail("Choose one of the four parties.", 400)
    try:
        cast_vote(session["voter_pk"], party)
    except AlreadyVoted:
        end_session()
        return fail("You have already voted.", 409)
    end_session()
    return jsonify(status="success", message="Your vote has been recorded."), 201


# End the session
@bp.post("/logout")
def logout():
    end_session()
    return jsonify(status="success")
