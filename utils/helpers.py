import pandas as pd

def load_data():
    try:
        return pd.read_csv("data/expenses.csv")
    except:
        return pd.DataFrame(columns=["Date", "Description", "Amount", "Category"])

def save_data(data):
    data.to_csv("data/expenses.csv", index=False)

def calculate_summary(data):
    return data.groupby("Category")["Amount"].sum()
