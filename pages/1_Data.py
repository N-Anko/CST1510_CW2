"""
pages/1_Data.py - Week 11: look at the data, search it and sort it.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login

st.set_page_config(page_title="Data", layout="wide")
require_login()
field = st.session_state.get("saved_field")
if field == "Data Science and AI":
    TABLE = "records" 
elif field == "IT":
    TABLE = "It_table" 
elif field == "Cybersecurity":
    TABLE = "Cybersecurity_table"
else:
    st.warning("Pick your field first") 
    st.stop()
st.title("Data")
conn = connect_database()

try:
    df = get_all_records(conn,TABLE)
except Exception:          # the records table does not exist yet
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

# search
left, right = st.columns([1, 2])
search_column = left.selectbox("Search in column", get_columns(conn,TABLE))
search_text = right.text_input("Contains")
if search_text:
    df = search_records(conn, search_column, search_text,TABLE)

# sort
sort_column = st.selectbox("Sort by", df.columns)
largest_first = st.checkbox("Largest first", value=True)
df = df.sort_values(sort_column, ascending=not largest_first)

rows_showed = st.slider("How many rows to display", min_value=1, max_value=len(df) if len(df) > 1 else 2, value=min(10, len(df)))
df = df.head(rows_showed)

st.caption(f"Showing {len(df)} of {count_records(conn,TABLE)} rows")
st.dataframe(df, hide_index=True)
conn.close()