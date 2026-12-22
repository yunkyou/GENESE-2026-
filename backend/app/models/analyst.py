from app import db


# People who may see results. Passwords are bcrypt hashes.
class Analyst(db.Model):
    __tablename__ = "analysts"

    id = db.Column(db.Integer, primary_key=True)
    analyst_id = db.Column(db.String(8), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False, default="")
    surname = db.Column(db.String(100), nullable=False, default="")
    password_hash = db.Column(db.String(255), nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
