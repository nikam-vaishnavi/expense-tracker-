import pandas as pd
import json
from datetime import date


class DailyLimitCalculator:
    def __init__(self, remaining: float, days_left: int):
        self.remaining = remaining
        self.days_left = max(days_left, 1)

    def calculate(self) -> float:
        if self.remaining <= 0:
            return 0.0
        return round(self.remaining / self.days_left, 2)

    def get_status(self, today_spent: float) -> dict:
        limit = self.calculate()
        left = limit - today_spent
        if today_spent == 0:
            status = "Fresh"
            color = "#43E97B"
        elif today_spent <= limit * 0.5:
            status = "Good"
            color = "#43E97B"
        elif today_spent <= limit:
            status = "Caution"
            color = "#F7971E"
        else:
            status = "Exceeded"
            color = "#FF6584"
        return {"status": status, "color": color, "left": max(left, 0), "limit": limit}
