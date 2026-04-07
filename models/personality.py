import pandas as pd
from datetime import date


class PersonalityClassifier:
    PERSONALITIES = {
        "Saver": {
            "emoji": "🟢",
            "title": "The Saver",
            "description": "You're a financial ninja! You spend wisely and always stay under budget.",
            "color": "#43E97B",
            "badge_color": "#0d2b1a",
            "tips": [
                "Keep it up! Consider investing your savings.",
                "You could explore SIPs or mutual funds.",
                "Your emergency fund is probably healthy!"
            ]
        },
        "Balanced": {
            "emoji": "🟡",
            "title": "The Balancer",
            "description": "You live well without going overboard. Small tweaks can make you a Saver.",
            "color": "#F7971E",
            "badge_color": "#2b2000",
            "tips": [
                "Try cutting 10% from your top spending category.",
                "A small daily budget can go a long way.",
                "You're close to being a Saver!"
            ]
        },
        "Overspender": {
            "emoji": "🔴",
            "title": "The Overspender",
            "description": "Your wallet is running a marathon with no finish line. Time to rein it in!",
            "color": "#FF6584",
            "badge_color": "#2b0a0f",
            "tips": [
                "Set strict daily limits immediately.",
                "Identify your top 2 splurge categories and cut them.",
                "Try the 24-hour rule before any purchase."
            ]
        }
    }

    def __init__(self, expenses: pd.DataFrame, budget: float):
        self.expenses = expenses
        self.budget = budget
        self.today = date.today()

    def _get_month_spent(self) -> float:
        if self.expenses.empty:
            return 0.0
        df = self.expenses.copy()
        df["date"] = pd.to_datetime(df["date"]).dt.date
        mask = df["date"].apply(lambda d: d.year == self.today.year and d.month == self.today.month)
        return float(df[mask]["amount"].sum())

    def classify(self) -> dict:
        if self.budget <= 0:
            return self.PERSONALITIES["Balanced"]

        spent = self._get_month_spent()
        ratio = spent / self.budget

        if ratio <= 0.75:
            p_type = "Saver"
        elif ratio <= 0.95:
            p_type = "Balanced"
        else:
            p_type = "Overspender"

        result = dict(self.PERSONALITIES[p_type])
        result["type"] = p_type
        result["ratio"] = ratio
        result["spent"] = spent
        result["budget"] = self.budget
        return result
