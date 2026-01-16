import streamlit as st
import pandas as pd
from datetime import datetime
import os

FILE = "expenses.csv"

def load_data():
    if os.path.exists(FILE):
        df = pd.read_csv(FILE)
        df["Date"] = pd.to_datetime(df["Date"])
        return df
    return pd.DataFrame(columns=["Date", "Amount", "Category", "Note"])

def save_data(df):
    df.to_csv(FILE, index=False)

st.set_page_config(page_title="Smart Expense Tracker", layout="wide", page_icon="💰")

st.title("💰 Smart Expense Tracker")

df = load_data()

# ------------------ ADD EXPENSE ------------------
with st.sidebar:
    st.header(" Add Expense")

    date = st.date_input("Date", datetime.today())
    amount = st.number_input("Amount", min_value=0.0)
    category = st.selectbox("Category", ["Food", "Travel", "Shopping", "Bills", "Health", "Entertainment", "Other"])
    note = st.text_input("Note")

    if st.button("Add"):
        new_row = pd.DataFrame([[pd.Timestamp(date), amount, category, note]],
                               columns=df.columns)
        df = pd.concat([df, new_row], ignore_index=True)
        save_data(df)
        st.success("Added!")

# ------------------ FILTERS ------------------
st.sidebar.header(" Filters")

if not df.empty:
    min_date = df["Date"].min()
    max_date = df["Date"].max()

    date_range = st.sidebar.date_input("Date Range", [min_date, max_date])
    category_filter = st.sidebar.multiselect(
        "Category", df["Category"].unique(), default=df["Category"].unique()
    )

    filtered_df = df[
        (df["Date"] >= pd.to_datetime(date_range[0])) &
        (df["Date"] <= pd.to_datetime(date_range[1])) &
        (df["Category"].isin(category_filter))
    ]
else:
    filtered_df = df

# ------------------ DASHBOARD ------------------
col1, col2, col3 = st.columns(3)

if not filtered_df.empty:
    total = filtered_df["Amount"].sum()
    avg = filtered_df["Amount"].mean()
    count = len(filtered_df)

    col1.metric(" Total", f"₹{total:.2f}")
    col2.metric(" Avg Expense", f"₹{avg:.2f}")
    col3.metric(" Transactions", count)

# ------------------ TABLE ------------------
st.subheader(" Expenses")
st.dataframe(filtered_df, use_container_width=True)

# ------------------ CHARTS ------------------
if not filtered_df.empty:
    st.subheader("📊 Category Spend")
    cat_sum = filtered_df.groupby("Category")["Amount"].sum()
    st.bar_chart(cat_sum)

    # Monthly trend
    filtered_df = filtered_df.copy()
    filtered_df["Month"] = pd.to_datetime(filtered_df["Date"]).dt.to_period("M")
    monthly = filtered_df.groupby("Month")["Amount"].sum()
    
    st.subheader(" Monthly Trend")
    st.line_chart(monthly)

# ------------------ SMART INSIGHTS ------------------
st.subheader(" Smart Insights")

if not filtered_df.empty:
    top_category = cat_sum.idxmax()
    max_spend = cat_sum.max()

    if max_spend > 5000:
        st.warning(f" High spending on {top_category}: ₹{max_spend}")
    else:
        st.success(f" Spending is balanced. Top category: {top_category}")

    if avg > 1000:
        st.info(" Tip: Try reducing daily expenses.")
    else:
        st.info(" Great control over spending!")

else:
    st.info("Add some expenses to see insights.")