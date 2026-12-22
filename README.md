# GENESE: DEMOCRACY LAND E-VOTING SYSTEM 2026

<p align="center">
  **DEC E-VOTING HACKATHON CHALLENGE | DECEMBER 2026**
  <br>
  **TEAM GENESE**
</p>

<p align="center">
  <a href="https://genese2026.vercel.app">
    <img src="https://img.shields.io/badge/LIVE%20APP-VISIT%20GENESE-2563eb?style=for-the-badge" alt="Live App">
  </a>
  <img src="https://img.shields.io/badge/PYTHON-3.11%2B-blue?style=for-the-badge" alt="Python">
  <img src="https://img.shields.io/badge/BACKEND-FLASK-black?style=for-the-badge" alt="Flask">
</p>

---

<<<<<<< HEAD
## Deploy on Vercel with Supabase
1. In Vercel, under Settings > Environment Variables, set `DATABASE_URL`, `SECRET_KEY`, `VOTER_HASH_KEY` and `TERMINAL_PIN`.
2. Put the same values in `backend/.env` on your computer.
3. Load the data once from your computer: `cd backend`, then `python seed.py ../notebooks/hackathonData.xlsx`.
4. Redeploy in Vercel.

## API
POSTs send JSON with an `X-CSRFToken` header from `GET /api/csrf`. Errors return `{status, message}`.
=======
## THE PROBLEM
>>>>>>> c475d04 ( README)

The Democracy Land Electoral Commission (DEC) wants a prototype e-voting platform for provincial elections across four provinces (Ballotia, Liberia, Votara and Franchisia) and four parties (Red, Blue, Gold and Green).

**How can each registered voter cast exactly one vote, in their own province, while results stay auditable and votes stay secret?**

---

## THE TWO INTERFACES

| INTERFACE | DESCRIPTION |
|:--|:--|
| **VOTER PORTAL** | A voter enters their ID number, the system finds their registered province, and the voter casts one vote. |
| **ELECTION ANALYTICS DASHBOARD** | Analysts log in with an 8-digit ID and password and see registered voters, votes cast, turnout, party totals and live rankings. |

---

## DEC RULES THE SYSTEM IS DESIGNED TO ENFORCE

| # | RULE |
|:--:|:--|
| 01 | Only registered voters can reach the ballot. |
| 02 | Voters can vote only in their registered province. |
| 03 | Each voter can vote once. |
| 04 | Voters cannot open the analyst view, and analysts cannot open the voter view. |
| 05 | Analysts see totals only, never who voted for which party. |

---

## ELECTION INTEGRITY AND VOTER CONFIDENTIALITY

The design in our proposal:

- **ATOMIC VOTING:** Marking a voter as voted and storing the ballot happen in one database transaction.
- **DATA SEPARATION:** The voter register and the ballot ledger are separate, with no shared key.
- **CREDENTIAL PROTECTION:** Voter IDs and analyst passwords are intended to be stored only as salted hashes.
- **BALLOT INTEGRITY:** The proposed ballot ledger is append-only, hash-chained and carries no timestamp.
- **AUDITABILITY:** An audit check is designed to verify the chain and compare ballots with voters marked as voted.

These are design requirements; features not yet implemented and tested remain part of the prototype's development work.

---

## TECHNOLOGY STACK

| LAYER | TECHNOLOGY |
|:--|:--|
| Language | Python |
| Backend | Flask |
| Frontend | HTML, CSS and JavaScript |
| Database | SQLite for local development |
| ORM | Flask-SQLAlchemy |
| Forms and CSRF Protection | Flask-WTF |
| Rate Limiting | Flask-Limiter |
| Password Hashing | bcrypt |
| Data Loading | pandas and openpyxl |
| Testing | pytest |
| Hosting | Vercel for the frontend |

---

## REPOSITORY STRUCTURE

```text
GENESE-2026-/
│
├── analyst/                 # Analyst login and analytics dashboard
│
├── backend/                 # Flask backend and database
│   └── app/
│       ├── models/          # Database models
│       ├── routes/          # API routes
│       └── services/        # Application services
│
├── docs/                    # Project documentation
│   ├── architecture/
│   ├── presentation/
│   ├── proposal/
│   ├── security/
│   └── testing/
│
├── voter/                   # Voter portal and ballot interface
│
├── .gitignore
├── LICENSE
└── README.md
```

---

## RUNNING THE PROJECT LOCALLY

**PREREQUISITES**

- Python 3.11 or newer
- Git

**1. CLONE THE REPOSITORY**

```cmd
git clone https://github.com/yunkyou/GENESE-2026-.git
cd GENESE-2026-
```

**2. NAVIGATE TO THE BACKEND**

```cmd
cd backend
```

**3. CREATE AND ACTIVATE A VIRTUAL ENVIRONMENT**

```cmd
python -m venv .venv
.venv\Scripts\activate
```

**4. INSTALL DEPENDENCIES**

```cmd
pip install -r requirements.txt
```

**5. CONFIGURE ENVIRONMENT VARIABLES**

Create a `.env` file inside the backend folder:

```env
SECRET_KEY=your-secret-key
DATABASE_URL=sqlite:///genese_dev.db
FLASK_ENV=development
```

Use your own secret key. Never commit your `.env` file.

**6. INITIALISE THE DATABASE AND START THE APPLICATION**

```cmd
python init_db.py
python run.py
```

**BACKEND HEALTH CHECK:**

http://127.0.0.1:5000/api/health

---

## TESTING

Run the automated tests from the backend directory:

```cmd
python -m pytest
```

---

## DATA AND LIMITATIONS

- The voter register comes from the Hackathon Resource Data.
- This is a hackathon prototype and is not ready for a real election.
- The terminal province is a setting chosen for demonstration, not verified location.
- Full integration and security validation are still required before production use.

---

## HOW WE USED AI

We worked with an AI assistant together as a team, in shared sessions, so every member saw 
and challenged its suggestions. We used it to compare technology options and review our 
integrity and privacy design for gaps. Our team made the final decisions on the stack and the 
design and checked every requirement against the DEC brief. We  used AI for code review 
and test ideas during the build. 

---

## TEAM GENESE

| NAME | ROLE |
|:--|:--|
| **NDODZO SIDIDZHA (TEAM LEAD)** | Backend developer: API and database |
| **IBENATHI GQABI** | Data analyst: data cleaning, reporting and insights |
| **PHENYO MOKGELE** | Front end and user experience |

---

## LICENCE

**APACHE-2.0**

---

<p align="center">
  **TEAM GENESE | DEC E-VOTING HACKATHON 2026**
</p>