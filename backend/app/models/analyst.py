from app import db


class Analyst(db.Model):
    __tablename__ = "analysts"

    id = db.Column(db.Integer, primary_key=True)
    analyst_id = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)