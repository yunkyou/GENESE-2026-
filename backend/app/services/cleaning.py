"""Your notebook's cleaning steps, shared by the notebook and seed.py."""
import hashlib
import hmac

import bcrypt
import pandas as pd

PROVINCES = ["Ballotia", "Liberia", "Votara", "Franchisia"]
PARTIES = ["Red", "Blue", "Gold", "Green"]


def normalise_id(value, width):
    text = str(value).strip().replace(" ", "").removesuffix(".0")
    return text.zfill(width) if text.isdigit() and len(text) <= width else ""


def hash_voter_id(id_number, key):
    return hmac.new(key.encode(), id_number.encode(), hashlib.sha256).hexdigest()


def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def load_voters(path):
    df = pd.read_excel(path, sheet_name="Voter Data", dtype=str)
    df["Id"] = df["Id"].fillna("").map(lambda v: normalise_id(v, 13))
    df["Province"] = df["Province"].fillna("").str.strip().str.title()
    valid = df[(df["Id"] != "") & df["Province"].isin(PROVINCES)]
    unique = valid.drop_duplicates(subset=["Id"]).reset_index(drop=True)
    report = {
        "rows": len(df),
        "invalid_id_or_province": len(df) - len(valid),
        "duplicate_ids": len(valid) - len(unique),
        "ids_in_two_provinces": int((valid.groupby("Id")["Province"].nunique() > 1).sum()),
        "loaded": len(unique),
    }
    return unique[["Id", "Province"]], report


def load_analysts(path):
    df = pd.read_excel(path, sheet_name="Analyst Data", dtype=str).fillna("")
    for column in ["Name", "Surname", "Password"]:
        df[column] = df[column].str.strip()
    df["AnalystId"] = df["AnalystId"].map(lambda v: v.strip().upper() if len(v.strip())==8 and v.strip().isalnum() else str())
    df = df[(df["AnalystId"] != "") & (df["Password"] != "")]
    return df.drop_duplicates(subset=["AnalystId"]).reset_index(drop=True)
