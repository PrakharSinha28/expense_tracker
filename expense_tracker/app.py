import streamlit as st
import pandas as pd
import datetime as dt

from expense_tracker import add_expense, analyze_expense

st.title("Expense Tracker")

# --- INPUT SECTION ---
name = st.text_input("Your Name")

date_input = st.text_input("Date (YYYY-MM-DD or today)")
desc = st.text_input("Description")
amount = st.number_input("Amount", min_value=0.0)

# --- ADD BUTTON ---
if st.button("Add Expense"):
    try:
        if date_input == "today":
            date = dt.date.today()
        else:
            date = dt.date.fromisoformat(date_input)

        df, new = add_expense(name, date, desc, amount)

        st.success("Expense added!")
        st.dataframe(new)

    except:
        st.error("Invalid input")

# --- ANALYSIS SECTION ---
st.subheader("Analyze Expenses")

if st.button("Show Analysis"):
    try:
        df = pd.read_csv(f"{name}.csv")
        fig1, fig2, fig3 = analyze_expense(df)

        st.plotly_chart(fig1)
        st.plotly_chart(fig2)
        st.plotly_chart(fig3)

    except:
        st.warning("No data found")