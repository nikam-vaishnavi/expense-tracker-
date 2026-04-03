import streamlit as st
import pandas as pd
import pickle
from utils.helpers import load_data, save_data, calculate_summary
import matplotlib.pyplot as plt

st.set_page_config(page_title="Hostel Expense Manager", layout="wide")

model = pickle.load(open("model/model.pkl", "rb"))
vectorizer = pickle.load(open("model/vectorizer.pkl", "rb"))

data = load_data()

st.sidebar.title("🏠 Hostel Manager")
page = st.sidebar.radio("Navigate", ["Dashboard", "Add Expense", "Analysis"])

st.sidebar.header("💰 Budget")
budget = st.sidebar.number_input("Monthly Budget (₹)", value=10000)

if page == "Dashboard":
    st.title("📊 Dashboard")
    total = data["Amount"].sum() if not data.empty else 0
    savings = budget - total

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Spending", f"₹{total:.2f}")
    col2.metric("Budget", f"₹{budget}")
    col3.metric("Savings", f"₹{savings:.2f}")

    if savings < 0:
        st.error("⚠️ You exceeded your budget!")
    else:
        st.success("✅ You're within budget!")

elif page == "Add Expense":
    st.title("➕ Add New Expense")

    with st.form("expense_form"):
        date = st.date_input("Date")
        description = st.text_input("Description")
        amount = st.number_input("Amount", min_value=0.0)

        submit = st.form_submit_button("Add Expense")

        if submit and description:
            X_vec = vectorizer.transform([description])
            category = model.predict(X_vec)[0]

            new_data = pd.DataFrame([{
                "Date": date,
                "Description": description,
                "Amount": amount,
                "Category": category
            }])

            data = pd.concat([data, new_data], ignore_index=True)
            save_data(data)

            st.success(f"✅ Expense added under '{category}' category")

elif page == "Analysis":
    st.title("📈 Expense Analysis")

    if data.empty:
        st.warning("No data available. Add some expenses first.")
    else:
        summary = calculate_summary(data)

        fig, ax = plt.subplots()
        summary.plot(kind="pie", autopct="%1.1f%%", ax=ax)
        ax.set_ylabel("")
        st.pyplot(fig)

        st.dataframe(data)

        st.subheader("💡 Smart Advice")
        total = data["Amount"].sum()

        for cat, val in summary.items():
            percent = (val / total) * 100

            if percent > 40:
                st.warning(f"⚠️ High spending on {cat}")
            elif percent < 10:
                st.info(f"💡 Low spending on {cat}")

        st.success("Analysis complete!")
