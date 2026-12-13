"""
fetch_data.py - Week 8: get data from an API and save it as DATA/raw.csv.

Run it:  python fetch_data.py
"""

from pathlib import Path

import pandas as pd
import requests
field = "Cybersecurity"
# ---- Settings: the only part you change for your own data ----------------

URL = "https://disease.sh/v3/covid-19/countries" if field == "Data science and AI" else "https://api.github.com/orgs/python/repos" if field == "IT" else ""
PARAMS = {} if field == "Data science and AI" else {"per_page": 100} if field == "IT" else {} # parameters for the API request (if any)
RECORDS_KEY = None if (field == "Data science and AI") or (field == "IT") else "data" # the key that holds the list of records (None if the reply is already a list)

RENAME = {}                       # ugly column name -> short column name
KEEP = ["country", "continent", "cases", "deaths", "population"] if field == "Data science and AI" else ["name", "description", "language","stargazers_count","watchers_count"] if field == "IT" else ["name", "description", "category"]
MUST_HAVE = ["cases", "continent"] if field == "Data science and AI" else ["name", "description"] if field == "IT" else ["name", "description"] # drop any row that is empty in these columns

if field == "Data science and AI":
    RAW_FILE = Path(__file__).parent / "DATA" / "raw.csv"
elif field == "IT":
    RAW_FILE = Path(__file__).parent / "DATA" / "IT_raw.csv"
else:
    RAW_FILE = Path(__file__).parent / "DATA" / "CyberSecurity.csv"

# ---- The functions ----------------------------------------------------------


def get_data(url, params):
    """Ask the API for data. Returns the JSON reply, or None if something went wrong."""
    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()          # turns 404, 500 ... into an error
        return response.json()
    except requests.RequestException as error:
        print("Could not get the data:", error)
        return None


def make_table(data, records_key):
    """Turn the JSON reply into a pandas table."""
    records = data[records_key] if records_key else data
    return pd.json_normalize(records, sep="_")      # nested {"a": {"b": 1}} becomes column a_b


def tidy_data(df):
    """Rename, keep and clean the columns."""
    df = df.rename(columns=RENAME)
    # Extra cleaning for your own data can go here (the earthquake example in Step 5 shows two lines).
    df = df[KEEP]
    df = df.dropna(subset=MUST_HAVE)
    return df


def save_data(df, path):
    """Save the table as a CSV file."""
    path.parent.mkdir(exist_ok=True)
    df.to_csv(path, index=False)
    print(f"Saved {len(df)} rows to {path}")


if __name__ == "__main__":
    data = get_data(URL, PARAMS)
    if data is not None:
        table = make_table(data, RECORDS_KEY)
        table = tidy_data(table)
        print(table.head())
        save_data(table, RAW_FILE)