# DEC E-Voting System Hackathon Challenge GENESE-2026-
DEMOCRACY LAND E-VOTING SYSTEM 2026


## Run the backend (Python 3.11+)
    cd backend
    pip install -r requirements.txt
    cp .env.example .env        # then set your own secrets
    python seed.py ../notebooks/hackathonData.xlsx
    python run.py               # http://127.0.0.1:5000
    python -m pytest

Production: `gunicorn -w 1 --threads 16 run:app`, with MySQL and `mysql_grants.sql`.
Changing SECRET_KEY breaks verification of stored ballots. Changing VOTER_HASH_KEY stops voter lookup.

## Deploy on Vercel with Supabase
1. In Vercel, under Settings > Environment Variables, set `DATABASE_URL`, `SECRET_KEY`, `VOTER_HASH_KEY` and `TERMINAL_PIN`.
2. Put the same values in `backend/.env` on your computer.
3. Load the data once from your computer: `cd backend`, then `python seed.py ../notebooks/hackathonData.xlsx`.
4. Redeploy in Vercel.

## API
POSTs send JSON with an `X-CSRFToken` header from `GET /api/csrf`. Errors return `{status, message}`.

| Method and path | Body |
| --- | --- |
| GET, POST /api/terminal | province, pin |
| POST /api/voter/login | id_number |
| GET /api/voter/session | |
| POST /api/voter/vote | party |
| POST /api/logout | |
| POST /api/analyst/login | analyst_id, password |
| GET /api/analyst/results | |
| GET /api/analyst/stream (live, SSE) | |
| GET /api/analyst/audit | |
| GET /api/analyst/audit-logs | |
