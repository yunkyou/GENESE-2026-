"""Usage: python seed.py path/to/hackathonData.xlsx [--reset]"""
import argparse

from sqlalchemy import text

from app import create_app, db
from app.models import Voter, Analyst, Ballot, ChainHead
from app.services.cleaning import load_voters, load_analysts, hash_voter_id, hash_password


# Create the tables and load the cleaned spreadsheet
def seed(app, path, reset=False):
    with app.app_context():
        if reset:
            db.drop_all()
        db.create_all()  # create any table that does not exist yet
        # Supabase also exposes tables through its own web API. Row Level Security
        # with no policies blocks that route. This app is not affected, because it
        # connects as the table owner.
        if db.engine.dialect.name == "postgresql":
            for table in db.metadata.tables:
                db.session.execute(text(f'ALTER TABLE "{table}" ENABLE ROW LEVEL SECURITY'))
            db.session.commit()
        if db.session.query(Voter).first() or db.session.query(Ballot).first():
            raise SystemExit("Database already has data. Use --reset to wipe it.")
        voters, report = load_voters(path)
        analysts = load_analysts(path)
        key = app.config["VOTER_HASH_KEY"]
        db.session.add_all(Voter(voter_hash=hash_voter_id(v.Id, key), province=v.Province)
                           for v in voters.itertuples())
        db.session.add_all(Analyst(analyst_id=a.AnalystId, name=a.Name, surname=a.Surname,
                                   password_hash=hash_password(a.Password)) for a in analysts.itertuples())
        db.session.add(ChainHead(id=1))
        db.session.commit()
        report["analysts"] = len(analysts)
        return report


# Run from the command line
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path")
    parser.add_argument("--reset", action="store_true")
    args = parser.parse_args()
    print(seed(create_app(), args.path, args.reset))
