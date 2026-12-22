# Tables for the ballots and the hash chain
from app import db


class Ballot(db.Model):
    """No voter reference and no timestamp, so a ballot cannot be traced."""
    __tablename__ = "ballots"

    seq = db.Column(db.Integer, primary_key=True, autoincrement=False)  # chain order
    ballot_id = db.Column(db.String(32), unique=True, nullable=False)
    province = db.Column(db.String(50), nullable=False, index=True)
    party = db.Column(db.String(50), nullable=False)
    prev_hash = db.Column(db.String(64), nullable=False)
    ballot_hash = db.Column(db.String(64), unique=True, nullable=False)


class ChainHead(db.Model):
    """One row. Locks concurrent votes into one chain and exposes deleted tail ballots."""
    __tablename__ = "chain_head"

    id = db.Column(db.Integer, primary_key=True)
    length = db.Column(db.Integer, nullable=False, default=0)
    last_hash = db.Column(db.String(64), nullable=False, default="0" * 64)
