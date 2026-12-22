import hashlib
import hmac
import secrets

from flask import current_app
from sqlalchemy import func, select, update

from app import db
from app.models import Voter, Ballot, ChainHead
from app.services.cleaning import PROVINCES, PARTIES


class AlreadyVoted(Exception):
    pass


# Each ballot's hash includes the one before it, forming a chain
def _ballot_hash(seq, ballot_id, province, party, prev_hash):
    # Keyed, so someone who can edit the database cannot recompute the chain.
    message = f"{seq}|{ballot_id}|{province}|{party}|{prev_hash}".encode()
    return hmac.new(current_app.config["SECRET_KEY"].encode(), message, hashlib.sha256).hexdigest()


# Core voting logic
def cast_vote(voter_pk, party):
    """Mark the voter and store the ballot in one transaction."""
    db.session.rollback()  # start a fresh transaction
    try:
        # Conditional update: of two simultaneous requests only one changes a row.
        marked = db.session.execute(
            update(Voter)
            .where(Voter.id == voter_pk, Voter.has_voted.is_(False), Voter.is_active.is_(True))
            .values(has_voted=True)
        )
        if marked.rowcount != 1:
            raise AlreadyVoted
        # Updating the head first locks it until commit.
        db.session.execute(update(ChainHead).where(ChainHead.id == 1).values(length=ChainHead.length + 1))
        seq, prev_hash = db.session.execute(
            select(ChainHead.length, ChainHead.last_hash).where(ChainHead.id == 1)
        ).one()
        province = db.session.scalar(select(Voter.province).where(Voter.id == voter_pk))
        ballot_id = secrets.token_hex(16)
        digest = _ballot_hash(seq, ballot_id, province, party, prev_hash)
        db.session.add(Ballot(seq=seq, ballot_id=ballot_id, province=province, party=party,
                              prev_hash=prev_hash, ballot_hash=digest))
        db.session.execute(update(ChainHead).where(ChainHead.id == 1).values(last_hash=digest))
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise


# Totals, turnout and ranking for one group
def _summary(registered, votes):
    cast = sum(votes.values())
    ranking = sorted(({"party": p, "votes": v} for p, v in votes.items()), key=lambda r: -r["votes"])
    return {"registered": registered, "votes_cast": cast,
            "turnout": round(100 * cast / registered, 2) if registered else 0,
            "votes": votes, "ranking": ranking}


# Counts per province and overall
def results():
    """Aggregates only."""
    registered = dict(db.session.execute(
        select(Voter.province, func.count()).where(Voter.is_active.is_(True)).group_by(Voter.province)).all())
    counts = {(prov, party): n for prov, party, n in db.session.execute(
        select(Ballot.province, Ballot.party, func.count()).group_by(Ballot.province, Ballot.party))}
    provinces = {p: _summary(registered.get(p, 0), {x: counts.get((p, x), 0) for x in PARTIES})
                 for p in PROVINCES}
    overall = _summary(sum(registered.values()),
                       {x: sum(provinces[p]["votes"][x] for p in PROVINCES) for x in PARTIES})
    return {"overall": overall, "provinces": provinces}


# Recalculate every hash and compare ballots with voters marked as voted
def audit_chain():
    prev_hash, count, broken_at = "0" * 64, 0, None
    for b in db.session.scalars(select(Ballot).order_by(Ballot.seq)):
        count += 1
        expected = _ballot_hash(b.seq, b.ballot_id, b.province, b.party, prev_hash)
        if b.seq != count or b.prev_hash != prev_hash or b.ballot_hash != expected:
            broken_at = count
            break
        prev_hash = b.ballot_hash
    head = db.session.get(ChainHead, 1)
    chain_ok = broken_at is None and head.length == count and head.last_hash == prev_hash

    voted = dict(db.session.execute(
        select(Voter.province, func.count()).where(Voter.has_voted.is_(True)).group_by(Voter.province)).all())
    ballots = dict(db.session.execute(
        select(Ballot.province, func.count()).group_by(Ballot.province)).all())
    mismatches = {p: {"voted": voted.get(p, 0), "ballots": ballots.get(p, 0)}
                  for p in PROVINCES if voted.get(p, 0) != ballots.get(p, 0)}
    return {"intact": chain_ok and not mismatches, "chain_ok": chain_ok,
            "broken_at": broken_at, "mismatches": mismatches}
