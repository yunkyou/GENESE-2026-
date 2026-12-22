from app import create_app, db
from app.models import Voter, Analyst, Ballot, AuditLog

app = create_app()

with app.app_context():
    db.create_all()
    print("Genese database tables created successfully!")