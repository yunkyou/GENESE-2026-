from datetime import datetime, timezone
from app import db


class Ballot(db.Model):
    __tablename__ = "ballots"

    id = db.Column(db.Integer, primary_key=True)
    province = db.Column(db.String(50), nullable=False, index=True)
    party = db.Column(db.String(50), nullable=False)
    cast_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )