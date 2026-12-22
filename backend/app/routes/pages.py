"""Serves your existing voter/ and analyst/ folders, with role checks on the pages."""
from pathlib import Path

from flask import Blueprint, redirect, send_from_directory, session

ROOT = Path(__file__).resolve().parents[3]
bp = Blueprint("pages", __name__)


# The home page opens the voter login
@bp.get("/")
def home():
    return redirect("/voter/login.html")


# Voter pages are closed to logged-in analysts
@bp.get("/voter/<path:filename>")
def voter_files(filename):
    if filename.lower().endswith((".html", ".htm")) and session.get("role") == "analyst":
        return redirect("/analyst/dashboard.html")
    return send_from_directory(ROOT / "voter", filename)


# Dashboard pages require an analyst login
@bp.get("/analyst/<path:filename>")
def analyst_files(filename):
    is_page = filename.lower().endswith((".html", ".htm"))
    if is_page and filename != "analyst_Login.html" and session.get("role") != "analyst":
        return redirect("/analyst/analyst_Login.html")
    return send_from_directory(ROOT / "analyst", filename)
