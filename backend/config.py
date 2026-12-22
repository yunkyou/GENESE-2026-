# Settings for the app. Secret values come from the .env file, never from the code.
import os
from datetime import timedelta
from dotenv import load_dotenv
from sqlalchemy.pool import NullPool

load_dotenv()

# Vercel sets the VERCEL variable by itself, so the live site always counts as production
ON_VERCEL = bool(os.getenv("VERCEL"))
PRODUCTION = ON_VERCEL or os.getenv("FLASK_ENV") == "production"


# Read a secret. In production, stop if it is missing.
def secret(name, dev_default):
    value = os.getenv(name)
    if not value and PRODUCTION:
        raise RuntimeError(f"{name} must be set in production")
    return value or dev_default


# Turn the DATABASE_URL into the form SQLAlchemy needs
def database_url():
    # strip() removes spaces or quotes that sneak in when pasting into Vercel
    url = os.getenv("DATABASE_URL", "").strip().strip("\"'")
    if not url:
        # Vercel's disk is read-only, so the local SQLite file cannot work there
        if ON_VERCEL:
            raise RuntimeError("DATABASE_URL must be set in Vercel's Environment Variables")
        return "sqlite:///genese_dev.db"  # used only on your own computer
    if ON_VERCEL and url.startswith('sqlite'):
        raise RuntimeError('SQLite address in DATABASE_URL. Use the Supabase pooler string')
    if "[YOUR" in url:
        raise RuntimeError("Replace [YOUR-DATABASE-PASSWORD] in DATABASE_URL with the real password")
    # Supabase shows "postgresql://". We name the driver (psycopg2) explicitly,
    # because it is the one listed in requirements.txt
    for prefix in ("postgresql://", "postgres://"):
        if url.startswith(prefix):
            return url.replace(prefix, "postgresql+psycopg2://", 1)
    return url.replace("mysql://", "mysql+pymysql://", 1)  # MySQL still works


# Connection settings, which differ for Supabase
def engine_options(url):
    if url.startswith("postgresql"):
        # Supabase's pooler (port 6543) already keeps a pool of connections,
        # so the app opens one per request and closes it again (NullPool).
        # sslmode=require encrypts the traffic.
        return {"poolclass": NullPool,
                "connect_args": {"sslmode": "require", "connect_timeout": 10}}
    return {"pool_pre_ping": True}  # check a saved connection is alive before using it


# All Flask settings
class Config:
    SECRET_KEY = secret("SECRET_KEY", "development-only-change-me")
    VOTER_HASH_KEY = secret("VOTER_HASH_KEY", "development-only-voter-key")
    TERMINAL_PIN = secret("TERMINAL_PIN", "1234")
    DEFAULT_PROVINCE = os.getenv("DEFAULT_PROVINCE", "Ballotia")
    # Where the data lives (Supabase on Vercel, SQLite on your computer)
    SQLALCHEMY_DATABASE_URI = database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False  # not needed, saves memory
    SQLALCHEMY_ENGINE_OPTIONS = engine_options(SQLALCHEMY_DATABASE_URI)
    # Protect the login cookie from scripts and other sites
    # The host's proxy can make the Referer and Host differ.
    # The CSRF token is still required.
    WTF_CSRF_SSL_STRICT = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = PRODUCTION
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)
    VOTER_LOGIN_LIMIT = os.getenv("VOTER_LOGIN_LIMIT", "60 per minute")
    ANALYST_LOGIN_LIMIT = os.getenv("ANALYST_LOGIN_LIMIT", "5 per minute")
    SSE_INTERVAL = 1.0
