import streamlit as st
import pickle
import pandas as pd
from utils.db import connect, create_tables
from utils.auth import register_user, login_user

st.set_page_config(page_title="Expense Manager", layout="wide")
create_tables()

model = pickle.load(open("model/model.pkl","rb"))
vectorizer = pickle.load(open("model/vectorizer.pkl","rb"))

if "user" not in st.session_state:
    st.session_state.user=None

if not st.session_state.user:
    st.title("Login/Register")
    choice=st.radio("Menu",["Login","Register"])
    u=st.text_input("Username")
    p=st.text_input("Password",type="password")
    if choice=="Register":
        if st.button("Register"):
            register_user(u,p)
            st.success("Registered")
    else:
        if st.button("Login"):
            if login_user(u,p):
                st.session_state.user=u
                st.rerun()
            else:
                st.error("Invalid")
else:
    conn=connect()
    st.sidebar.title(st.session_state.user)
    page=st.sidebar.radio("Menu",["Dashboard","Add"])

    df=pd.read_sql(f"SELECT * FROM expenses WHERE username='{st.session_state.user}'",conn)

    if page=="Dashboard":
        st.title("Dashboard")
        if not df.empty:
            st.metric("Total",df["amount"].sum())
            st.bar_chart(df.groupby("category")["amount"].sum())
        else:
            st.info("No data")

    else:
        d=st.date_input("Date")
        desc=st.text_input("Desc")
        amt=st.number_input("Amount")
        if st.button("Add"):
            X=vectorizer.transform([desc])
            cat=model.predict(X)[0]
            conn.execute("INSERT INTO expenses VALUES (?,?,?,?,?)",(st.session_state.user,str(d),desc,amt,cat))
            conn.commit()
            st.success("Added")
