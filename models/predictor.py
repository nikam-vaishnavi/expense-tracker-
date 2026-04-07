import pandas as pd
import numpy as np
from datetime import date, timedelta


class SurvivalPredictor:
    def __init__(self, expenses: pd.DataFrame, budget: float):
        self.expenses = expenses
        self.budget = budget
        self.today = date.today()

    def _get_recent_daily_avg(self, days=7) -> float:
        if self.expenses.empty:
            return 0.0
        df = self.expenses.copy()
        df["date"] = pd.to_datetime(df["date"]).dt.date
        cutoff = self.today - timedelta(days=days)
        recent = df[df["date"] > cutoff]
        if recent.empty:
            return 0.0
        total = recent["amount"].sum()
        return float(total / days)

    def _get_month_spent(self) -> float:
        if self.expenses.empty:
            return 0.0
        df = self.expenses.copy()
        df["date"] = pd.to_datetime(df["date"]).dt.date
        mask = df["date"].apply(lambda d: d.year == self.today.year and d.month == self.today.month)
        return float(df[mask]["amount"].sum())

    def predict_survival_days(self) -> int:
        remaining = self.budget - self._get_month_spent()
        avg_daily = self._get_recent_daily_avg()
        if avg_daily <= 0:
            # No recent spend → assume will last full month
            return self._get_days_left()
        return max(0, int(remaining / avg_daily))

    def get_avg_daily_spend(self) -> float:
        return round(self._get_recent_daily_avg(), 2)

    def get_projected_monthly_total(self) -> float:
        spent = self._get_month_spent()
        avg = self._get_recent_daily_avg()
        days_left = self._get_days_left()
        return round(spent + avg * days_left, 2)

    def _get_days_left(self) -> int:
        import calendar
        days_in_month = calendar.monthrange(self.today.year, self.today.month)[1]
        return max(days_in_month - self.today.day + 1, 1)

    def get_risk_level(self) -> str:
        survival = self.predict_survival_days()
        days_left = self._get_days_left()
        if survival >= days_left:
            return "Low Risk"
        elif survival >= days_left * 0.5:
            return "Medium Risk"
        else:
            return "High Risk"

    def get_burn_rate_projection(self) -> pd.DataFrame:
        if self.expenses.empty:
            return pd.DataFrame()
        df = self.expenses.copy()
        df["date"] = pd.to_datetime(df["date"]).dt.date
        today = self.today
        start = today.replace(day=1)

        # Actual cumulative
        daily = df[df["date"] >= start].groupby("date")["amount"].sum().reset_index()
        daily = daily.sort_values("date")

        all_dates = pd.date_range(start, today).date
        actual_map = dict(zip(daily["date"], daily["amount"]))
        cum = 0
        rows = []
        for d in all_dates:
            cum += actual_map.get(d, 0)
            rows.append({"date": d, "actual": cum, "projected": None})

        # Project forward
        avg = self._get_recent_daily_avg()
        last_cum = rows[-1]["actual"] if rows else 0
        import calendar
        last_day = calendar.monthrange(self.today.year, self.today.month)[1]
        month_end = date(self.today.year, self.today.month, last_day)

        future_dates = pd.date_range(today + timedelta(1), month_end).date
        for d in future_dates:
            last_cum += avg
            rows.append({"date": d, "actual": None, "projected": last_cum})

        return pd.DataFrame(rows)
