import pandas as pd
import numpy as np
from datetime import date, timedelta


class BehaviorInsights:
    def __init__(self, expenses: pd.DataFrame):
        self.expenses = expenses
        self.today = date.today()

    def generate_insights(self) -> list:
        insights = []
        if self.expenses.empty:
            return [{"icon": "💡", "text": "Add expenses to unlock personalized insights!", "type": "info"}]

        df = self.expenses.copy()
        df["date"] = pd.to_datetime(df["date"]).dt.date
        df["weekday"] = pd.to_datetime(df["date"]).dt.day_name()

        # Food frequency
        food = df[df["category"] == "Food"]
        recent_food = food[food["date"] >= self.today - timedelta(days=7)]
        if len(recent_food) >= 3:
            count = len(recent_food)
            avg_cost = recent_food["amount"].mean()
            insights.append({
                "icon": "🍕",
                "text": f"You ordered food {count}x this week → avg ₹{avg_cost:.0f}/order. Try cooking 2 days to save ₹{avg_cost*2:.0f}!",
                "type": "warning"
            })

        # Weekend spike
        weekend = df[df["weekday"].isin(["Saturday","Sunday"])]
        weekday_spend = df[~df["weekday"].isin(["Saturday","Sunday"])]["amount"].mean() if len(df) > 0 else 0
        weekend_spend = weekend["amount"].mean() if not weekend.empty else 0
        if weekend_spend > weekday_spend * 1.5 and weekday_spend > 0:
            insights.append({
                "icon": "📅",
                "text": f"Weekend spending spike detected! You spend ₹{weekend_spend:.0f}/txn on weekends vs ₹{weekday_spend:.0f} on weekdays.",
                "type": "warning"
            })

        # Top category
        cat_totals = df.groupby("category")["amount"].sum()
        if not cat_totals.empty:
            top_cat = cat_totals.idxmax()
            top_amt = cat_totals.max()
            insights.append({
                "icon": "🏆",
                "text": f"Your biggest spend category is {top_cat} at ₹{top_amt:,.0f}. This is where you can save the most!",
                "type": "info"
            })

        # Impulse purchases (many small transactions)
        small = df[df["amount"] < 100]
        if len(small) >= 5:
            total_small = small["amount"].sum()
            insights.append({
                "icon": "⚡",
                "text": f"You have {len(small)} small purchases under ₹100 totaling ₹{total_small:.0f}. These add up fast!",
                "type": "warning"
            })

        # Consistent saver
        recent_30 = df[df["date"] >= self.today - timedelta(days=30)]
        if not recent_30.empty:
            daily_avg = recent_30.groupby("date")["amount"].sum().mean()
            if daily_avg < 300:
                insights.append({
                    "icon": "🌟",
                    "text": f"Great discipline! Your daily average is just ₹{daily_avg:.0f}. You're on track for the month.",
                    "type": "success"
                })

        # UPI vs cash
        if "payment_mode" in df.columns:
            modes = df["payment_mode"].value_counts()
            top_mode = modes.index[0] if len(modes) > 0 else "UPI"
            insights.append({
                "icon": "💳",
                "text": f"You mostly pay via {top_mode}. Digital payments help you track better!",
                "type": "info"
            })

        # Evening spender
        # (we don't have time data, so use proxy: many entertainment/food in recent days)
        ent_food = df[df["category"].isin(["Entertainment","Food"])]
        if len(ent_food) >= 4:
            insights.append({
                "icon": "🌙",
                "text": f"You have {len(ent_food)} Food+Entertainment entries. Consider setting an evening spending cap.",
                "type": "info"
            })

        return insights[:6]  # Top 6

    def get_weekly_pattern(self) -> pd.DataFrame:
        if self.expenses.empty:
            return pd.DataFrame()
        df = self.expenses.copy()
        df["date"] = pd.to_datetime(df["date"])
        df["weekday"] = df["date"].dt.day_name()
        order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
        result = df.groupby("weekday")["amount"].sum().reindex(order, fill_value=0).reset_index()
        result.columns = ["day", "amount"]
        return result

    def get_category_frequency(self) -> pd.DataFrame:
        if self.expenses.empty:
            return pd.DataFrame()
        return self.expenses.groupby("category").size().reset_index(name="count").sort_values("count", ascending=False)

    def get_top_spending_days(self, n=5) -> pd.DataFrame:
        if self.expenses.empty:
            return pd.DataFrame()
        df = self.expenses.copy()
        df["date"] = pd.to_datetime(df["date"]).dt.date
        top = df.groupby("date").agg(amount=("amount","sum"), count=("amount","count")).reset_index()
        top = top.sort_values("amount", ascending=False).head(n)
        top["date"] = top["date"].astype(str)
        return top
