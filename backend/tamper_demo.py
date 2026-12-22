# Demo only (SQLite): secretly changes one ballot so the audit fails.
# Run it a second time to put the ballot back.
from sqlalchemy import text

from app import create_app, db

# Swapping pairs means running twice restores the original party
SWAP = """UPDATE ballots SET party = CASE party
  WHEN 'Red' THEN 'Blue' WHEN 'Blue' THEN 'Red' WHEN 'Gold' THEN 'Green' ELSE 'Gold' END
  WHERE seq = 1"""

with create_app().app_context():
    changed = db.session.execute(text(SWAP)).rowcount
    db.session.commit()
    print("Ballot 1 switched. Run the audit." if changed else "No ballots yet. Vote first.")
