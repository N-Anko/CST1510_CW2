"""
pages/2_Dashboard.py - Week 11: numbers and charts about the data.
"""

#Which category has the highest average value?


import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login
field = st.session_state.get("saved_field")
st.set_page_config(page_title="Dashboard", layout="wide")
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

st.title("Dashboard")
conn = connect_database()
df = get_all_records(conn,TABLE)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# choose what to look at
text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

category = st.sidebar.selectbox("Group by (text column)", text_columns)

    
value = st.sidebar.selectbox("Measure (number column)", number_columns)

# filter
choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value]) if field == "Data Science and AI" else df[df[category].isin(chosen)].dropna()

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# headline numbers
c1, c2, c3 = st.columns(3)
c1.metric("Rows", len(df))


c2.metric(f"Average {value}", round(df[value].mean(), 2))
c3.metric(f"Highest {value}", df[value].max())
# charts
left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.bar_chart(df[category].value_counts())

right.subheader(f"Average {value} per {category}")
right.bar_chart(df.groupby(category)[value].mean())

st.subheader(f"Every row: {value}")
st.line_chart(df[value].reset_index(drop=True))

st.subheader("Highest Average Value for each measure")
averageddf = df.groupby(category)[[v for v in number_columns]].mean().max()
st.dataframe(averageddf)
