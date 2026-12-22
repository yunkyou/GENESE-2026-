import sys
from sqlalchemy import func, select
from app import create_app, db
from app.models import Voter
from app.services.cleaning import load_voters, hash_voter_id
 
id_number, path = sys.argv[1], sys.argv[2]
voters, report = load_voters(path)
print("In spreadsheet:", id_number in set(voters.Id))
 
app = create_app()
with app.app_context():
    digest = hash_voter_id(id_number, app.config["VOTER_HASH_KEY"])
    print("Voters in database:", db.session.scalar(select(func.count()).select_from(Voter)))
    found = db.session.scalar(select(Voter.province).where(Voter.voter_hash == digest))
    print("Found in database, province:", found)