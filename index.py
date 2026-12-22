# Vercel starts the website from this file. It serves both the pages and the API.
import os
import sys

# Make the backend folder importable
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend"))

from app import create_app  # noqa: E402

app = create_app()
