# app.py
import os
from dotenv import load_dotenv
import pandas as pd
import plotly.express as px
import streamlit as st
from notion2pandas import Notion2PandasClient

st.set_page_config(page_title="Notion → Plotly", layout="wide")

load_dotenv()
NOTION_TOKEN = os.environ.get("NOTION_INTEGRATION_SECRET")
DATABASE_ID = os.environ.get("DATABASE_ID")
if not NOTION_TOKEN or not DATABASE_ID:
    st.error("Set NOTION_INTEGRATION_SECRET and DATABASE_ID.")
    st.stop()

@st.cache_data(ttl=60)
def fetch_df():
    client = Notion2PandasClient(auth=NOTION_TOKEN)
    return client.from_notion_DB_to_dataframe(database_id=DATABASE_ID)

left, right = st.columns([1, 5])
with left:
    if st.button("Refresh now"):
        fetch_df.clear()
        st.rerun()

    auto = st.toggle("Auto-refresh (30s)", value=False)
    if auto:
        st.components.v1.html(
            """
            <script>
              setTimeout(function () { window.location.reload(); }, 30000);
            </script>
            """,
            height=0,
        )

with right:
    st.caption("Data source: Notion database")

df = fetch_df()

keep_cols = ["Category", "Monthly Price"]
missing = [c for c in keep_cols if c not in df.columns]
if missing:
    st.warning(f"Missing columns: {missing}. Showing raw data.")
    st.dataframe(df, use_container_width=True)
else:
    total_per_category = (
        df[keep_cols]
        .groupby("Category", dropna=False)
        .sum(numeric_only=True)["Monthly Price"]
    )
    st.subheader("Monthly Expenses by Category")
    fig = px.pie(
        values=total_per_category.values,
        names=total_per_category.index,
        title="Monthly Expenses by Category",
    )
    st.plotly_chart(fig, use_container_width=True)
    with st.expander("Show aggregated table"):
        st.dataframe(
            total_per_category.reset_index().rename(columns={"Monthly Price": "Total"}),
            use_container_width=True,
        )
