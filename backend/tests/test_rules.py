# Automated tests of the DEC voting rules
import threading

import pandas as pd
import pytest
from sqlalchemy import text

from app import create_app, db
from config import Config
from seed import seed

IN_B, IN_L = "9001015000001", "9001015000002"


@pytest.fixture
# A fresh app with made-up data for each test
def app(tmp_path):
    xlsx = tmp_path / "data.xlsx"
    with pd.ExcelWriter(xlsx) as w:
        pd.DataFrame({"Id": [IN_B, IN_L, IN_B], "Province": ["Ballotia", "Liberia", "Ballotia"]}).to_excel(w, sheet_name="Voter Data", index=False)
        pd.DataFrame({"Name": ["A"], "Surname": ["B"], "AnalystId": ["00000001"], "Password": ["pass123"]}).to_excel(w, sheet_name="Analyst Data", index=False)

    class Test(Config):
        TESTING = True
        WTF_CSRF_ENABLED = False
        RATELIMIT_ENABLED = False
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{tmp_path / 't.db'}"

    application = create_app(Test)
    seed(application, xlsx)
    return application


# Helper: log in as a voter
def login(c, id_number=IN_B):
    return c.post("/api/voter/login", json={"id_number": id_number})


# Helper: a logged-in analyst
def analyst(app):
    c = app.test_client()
    assert c.post("/api/analyst/login", json={"analyst_id": "00000001", "password": "pass123"}).status_code == 200
    return c


# A voter votes once and it is counted
def test_vote_once_and_counted(app):
    c = app.test_client()
    assert login(c).status_code == 200
    assert c.post("/api/voter/vote", json={"party": "Red"}).status_code == 201
    assert login(c).status_code == 409
    a = analyst(app)
    assert a.get("/api/analyst/results").json["overall"]["votes"]["Red"] == 1
    assert a.get("/api/analyst/audit").json["intact"]


# Unregistered, wrong province and wrong role are refused
def test_refusals_and_roles(app):
    c = app.test_client()
    assert login(c, "1111111111111").status_code == 404
    assert login(c, IN_L).status_code == 403
    assert c.get("/api/analyst/results").status_code == 401
    assert c.get("/analyst/dashboard.html").status_code == 302
    assert analyst(app).get("/api/voter/session").status_code == 403


# Five requests at once still give only one vote
def test_simultaneous_double_vote(app):
    clients = [app.test_client() for _ in range(5)]
    for c in clients:
        login(c)
    codes = []
    threads = [threading.Thread(target=lambda c=c: codes.append(c.post("/api/voter/vote", json={"party": "Blue"}).status_code)) for c in clients]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert sorted(codes) == [201, 409, 409, 409, 409]


@pytest.mark.parametrize("sql", ["UPDATE ballots SET party='Gold'", "DELETE FROM ballots"])
# Editing or deleting a ballot fails the audit
def test_tampering_detected(app, sql):
    c = app.test_client()
    login(c)
    c.post("/api/voter/vote", json={"party": "Red"})
    with app.app_context():
        db.session.execute(text(sql))
        db.session.commit()
    assert not analyst(app).get("/api/analyst/audit").json["intact"]


# Requests without a token are rejected; live stream works
def test_csrf_and_stream(app):
    app.config["WTF_CSRF_ENABLED"] = True
    c = app.test_client()
    assert login(c).status_code == 400
    token = c.get("/api/csrf").json["csrf_token"]
    assert c.post("/api/voter/login", json={"id_number": IN_B}, headers={"X-CSRFToken": token}).status_code == 200
    app.config["WTF_CSRF_ENABLED"] = False
    first = next(iter(analyst(app).get("/api/analyst/stream").response))
    assert b"overall" in (first if isinstance(first, bytes) else first.encode())


# Behind a proxy the browser's address can differ from the server's
def test_login_through_proxy(app):
    app.config["WTF_CSRF_ENABLED"] = True
    c = app.test_client()
    url = "https://api.example.onrender.com"
    token = c.get("/api/csrf", base_url=url).json["csrf_token"]
    headers = {"X-CSRFToken": token, "Referer": "https://site.netlify.app/"}
    r = c.post("/api/voter/login", base_url=url, headers=headers, json={"id_number": IN_B})
    assert r.status_code == 200
    assert r.headers["Cache-Control"] == "no-store"
