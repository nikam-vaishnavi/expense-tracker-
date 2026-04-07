import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta
import json
import os

class DataManager:
    CATEGORY_EMOJI = {
        "Food": "🍕",
        "Transport": "🚗",
        "Entertainment": "🎬",
        "Health": "💊",
        "Shopping": "🛍️",
        "Utilities": "💡",
        "Education": "📚",
        "Rent": "🏠",
        "Other": "💸",
    }

    DATA_FILE = "data/expenses.json"
    CONFIG_FILE = "data/config.json"
    SHARED_FILE = "data/shared_expenses.json"

    def __init__(self):
        os.makedirs("data", exist_ok=True)
        self._init_files()

    def _init_files(self):
        if not os.path.exists(self.DATA_FILE):
            self._save_expenses(pd.DataFrame(columns=[
                "id", "amount", "description", "category", "date", "payment_mode"
            ]))
        if not os.path.exists(self.CONFIG_FILE):
            with open(self.CONFIG_FILE, "w") as f:
                json.dump({"budget": 15000}, f)
        if not os.path.exists(self.SHARED_FILE):
            self._save_shared(pd.DataFrame(columns=[
                "id", "amount", "description", "paid_by", "split_with", "date"
            ]))

    def _save_expenses(self, df):
        df.to_json(self.DATA_FILE, orient="records", date_format="iso")

    def _save_shared(self, df):
        df.to_json(self.SHARED_FILE, orient="records", date_format="iso")

    def get_expenses(self) -> pd.DataFrame:
        try:
            df = pd.read_json(self.DATA_FILE)
            if not df.empty:
                df["date"] = pd.to_datetime(df["date"]).dt.date
                df = df.sort_values("date", ascending=False).reset_index(drop=True)
            return df
        except:
            return pd.DataFrame(columns=["id","amount","description","category","date","payment_mode"])

    def add_expense(self, amount, description, category, expense_date, payment_mode):
        df = self.get_expenses()
        new_id = int(datetime.now().timestamp() * 1000)
        new_row = pd.DataFrame([{
            "id": new_id,
            "amount": float(amount),
            "description": description,
            "category": category,
            "date": str(expense_date),
            "payment_mode": payment_mode
        }])
        df = pd.concat([df, new_row], ignore_index=True)
        self._save_expenses(df)

    def get_budget(self) -> float:
        with open(self.CONFIG_FILE) as f:
            return json.load(f).get("budget", 15000)

    def set_budget(self, budget: float):
        with open(self.CONFIG_FILE, "w") as f:
            json.dump({"budget": budget}, f)

    def get_total_spent_this_month(self) -> float:
        df = self.get_expenses()
        if df.empty:
            return 0.0
        today = date.today()
        df["date"] = pd.to_datetime(df["date"]).dt.date
        mask = df["date"].apply(lambda d: d.year == today.year and d.month == today.month)
        return float(df[mask]["amount"].sum())

    def get_today_spent(self) -> float:
        df = self.get_expenses()
        if df.empty:
            return 0.0
        today = date.today()
        df["date"] = pd.to_datetime(df["date"]).dt.date
        return float(df[df["date"] == today]["amount"].sum())

    def get_today_expenses(self) -> pd.DataFrame:
        df = self.get_expenses()
        if df.empty:
            return df
        today = date.today()
        df["date"] = pd.to_datetime(df["date"]).dt.date
        return df[df["date"] == today].reset_index(drop=True)

    def get_days_left_in_month(self) -> int:
        import calendar
        today = date.today()
        days_in_month = calendar.monthrange(today.year, today.month)[1]
        return max(days_in_month - today.day + 1, 1)

    def get_recent_expenses(self, n=5) -> pd.DataFrame:
        df = self.get_expenses()
        return df.head(n)

    def get_daily_spending_df(self) -> pd.DataFrame:
        df = self.get_expenses()
        if df.empty:
            return pd.DataFrame(columns=["date","amount"])
        df["date"] = pd.to_datetime(df["date"]).dt.date
        today = date.today()
        start = today.replace(day=1)
        daily = df[df["date"] >= start].groupby("date")["amount"].sum().reset_index()
        daily = daily.sort_values("date")
        return daily

    def get_category_breakdown(self) -> pd.DataFrame:
        df = self.get_expenses()
        if df.empty:
            return pd.DataFrame(columns=["category","amount"])
        today = date.today()
        df["date"] = pd.to_datetime(df["date"]).dt.date
        mask = df["date"].apply(lambda d: d.year == today.year and d.month == today.month)
        monthly = df[mask]
        if monthly.empty:
            return pd.DataFrame(columns=["category","amount"])
        return monthly.groupby("category")["amount"].sum().reset_index().sort_values("amount", ascending=False)

    def get_monthly_summary(self) -> pd.DataFrame:
        df = self.get_expenses()
        if df.empty:
            return pd.DataFrame(columns=["month","amount"])
        df["date"] = pd.to_datetime(df["date"])
        df["month"] = df["date"].dt.to_period("M").astype(str)
        return df.groupby("month")["amount"].sum().reset_index().sort_values("month")

    def get_daily_limit_trend(self, days, daily_limit) -> pd.DataFrame:
        df = self.get_expenses()
        dates = [date.today() - timedelta(days=i) for i in range(days-1, -1, -1)]
        rows = []
        for d in dates:
            if not df.empty:
                df["date"] = pd.to_datetime(df["date"]).dt.date
                spent = float(df[df["date"] == d]["amount"].sum())
            else:
                spent = 0.0
            rows.append({"date": d.strftime("%d %b"), "spent": spent, "limit": daily_limit})
        return pd.DataFrame(rows)

    def clear_all(self):
        self._save_expenses(pd.DataFrame(columns=["id","amount","description","category","date","payment_mode"]))

    def import_expenses(self, df: pd.DataFrame):
        required = {"amount","description","category","date"}
        if not required.issubset(set(df.columns)):
            raise ValueError(f"CSV must have columns: {required}")
        existing = self.get_expenses()
        df["id"] = [int(datetime.now().timestamp()*1000) + i for i in range(len(df))]
        df["payment_mode"] = df.get("payment_mode", "UPI")
        merged = pd.concat([existing, df[["id","amount","description","category","date","payment_mode"]]], ignore_index=True)
        self._save_expenses(merged)

    def load_sample_data(self):
        import random
        categories = list(self.CATEGORY_EMOJI.keys())
        descs = {
            "Food": ["Swiggy order","Zomato dinner","Canteen lunch","Restaurant outing","Chai & snacks"],
            "Transport": ["Ola cab","Auto fare","Bus pass","Fuel","Rapido ride"],
            "Entertainment": ["Netflix","Movie tickets","Spotify","Steam game","Concert"],
            "Health": ["Medicine","Gym membership","Doctor visit","Health supplement"],
            "Shopping": ["Amazon order","Clothes","Stationery","Electronics"],
            "Utilities": ["Electricity bill","Internet","Mobile recharge"],
            "Education": ["Course fee","Books","Workshop"],
            "Rent": ["Monthly rent","Maintenance"],
            "Other": ["Miscellaneous","Gift","Donation"],
        }
        rows = []
        today = date.today()
        for i in range(60):
            d = today - timedelta(days=random.randint(0, 45))
            cat = random.choice(categories)
            amt = round(random.uniform(20, 1500), 0)
            desc = random.choice(descs[cat])
            rows.append({
                "id": int(datetime.now().timestamp()*1000) + i,
                "amount": amt,
                "description": desc,
                "category": cat,
                "date": str(d),
                "payment_mode": random.choice(["UPI","Cash","Card"])
            })
        df = pd.DataFrame(rows)
        self._save_expenses(df)

    # ── Shared expenses ────────────────────────────────────────────────────
    def get_shared_expenses(self) -> pd.DataFrame:
        try:
            return pd.read_json(self.SHARED_FILE)
        except:
            return pd.DataFrame(columns=["id","amount","description","paid_by","split_with","date"])

    def add_shared_expense(self, amount, description, paid_by, split_with):
        df = self.get_shared_expenses()
        new_row = pd.DataFrame([{
            "id": int(datetime.now().timestamp()*1000),
            "amount": float(amount),
            "description": description,
            "paid_by": paid_by,
            "split_with": json.dumps(split_with),
            "date": str(date.today())
        }])
        df = pd.concat([df, new_row], ignore_index=True)
        self._save_shared(df)

    def clear_shared_expenses(self):
        self._save_shared(pd.DataFrame(columns=["id","amount","description","paid_by","split_with","date"]))
