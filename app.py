from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

DATA = Path(__file__).parent / "data/processed/juvenile_cases_clean.csv"
LABELS = {"cases": "Total cases", "rate_per_lakh": "Rate per lakh children"}

st.set_page_config(page_title="Juvenile Crime Intelligence", layout="wide")
st.title("Juvenile Crime Intelligence Platform")

if not DATA.exists():
    st.error("No data yet. Run: python src/data/clean.py")
    st.stop()

df = pd.read_csv(DATA)
year = st.sidebar.selectbox("Year", sorted(df["year"].unique(), reverse=True))
state = st.sidebar.selectbox("State", sorted(df["state"].unique()))

now = df[df["year"] == year]
before = df[df["year"] == year - 1]
total = now["cases"].sum()
change = None
if not before.empty:
    old = before["cases"].sum()
    change = f"{(total - old) / old * 100:.1f}% vs {year - 1}"

most = now.loc[now["cases"].idxmax()]
highest = now.loc[now["rate_per_lakh"].idxmax()]

c1, c2, c3 = st.columns(3)
c1.metric("Total cases", f"{total:,}", change, delta_color="inverse")
c2.metric("Most cases", most["state"], f"{most['cases']:,} cases",
          delta_color="off")
c3.metric("Highest rate", highest["state"],
          f"{highest['rate_per_lakh']} per lakh", delta_color="off")

st.subheader(f"Top 15 states and UTs in {year}")
measure = st.radio("Measure", list(LABELS), format_func=LABELS.get,
                   horizontal=True)
chart = alt.Chart(now.nlargest(15, measure)).mark_bar().encode(
    x=alt.X(f"{measure}:Q", title=LABELS[measure]),
    y=alt.Y("state:N", sort="-x", title=None,
            axis=alt.Axis(labelLimit=300)),
    tooltip=["state", "cases", "rate_per_lakh"],
).properties(height=450)
st.altair_chart(chart)

st.subheader(f"Trend in {state}")
trend = df[df["state"] == state].astype({"year": str})
st.bar_chart(trend, x="year", y="cases")
st.dataframe(trend, hide_index=True)

st.caption(
    "Source: NCRB, Crime in India 2024, Table 5A.1. Reported cases only. "
    "Rates use 2011 Census child population."
)