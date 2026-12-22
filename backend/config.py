# Settings for the app. Secret values come from the .env file, never from the code.
import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

PRODUCTION = os.getenv("FLASK_ENV") == "production"


# Read a secret. In production, stop if it is missing.
def secret(name, dev_default):
    value = os.getenv(name)
    if not value and PRODUCTION:
        raise RuntimeError(f"{name} must be set in production")
    return value or dev_default


# All Flask settings
class Config:
    SECRET_KEY = secret("SECRET_KEY", "development-only-change-me")
    VOTER_HASH_KEY = secret("VOTER_HASH_KEY", "development-only-voter-key")
    TERMINAL_PIN = secret("TERMINAL_PIN", "1234")
    DEFAULT_PROVINCE = os.getenv("DEFAULT_PROVINCE", "Ballotia")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///genese_dev.db").replace(
        "mysql://", "mysql+pymysql://", 1)  # accept the address as Railway shows it
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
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
