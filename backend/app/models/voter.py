from app import db


# Voter register. Only a keyed hash of each ID is stored.
class Voter(db.Model):
    __tablename__ = "voters"

    id = db.Column(db.Integer, primary_key=True)
    voter_hash = db.Column(db.String(64), unique=True, nullable=False, index=True)
    province = db.Column(db.String(50), nullable=False, index=True)
    has_voted = db.Column(db.Boolean, nullable=False, default=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
