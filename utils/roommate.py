import pandas as pd
import json
from datetime import date
from collections import defaultdict


class RoomateSplitter:
    def __init__(self, data_manager):
        self.dm = data_manager

    def add_shared_expense(self, amount, description, paid_by, split_with):
        self.dm.add_shared_expense(amount, description, paid_by, split_with)

    def get_shared_expenses(self) -> pd.DataFrame:
        return self.dm.get_shared_expenses()

    def clear_shared_expenses(self):
        self.dm.clear_shared_expenses()

    def calculate_settlement(self) -> list:
        df = self.get_shared_expenses()
        if df.empty:
            return []

        # Net balance per person
        balances = defaultdict(float)
        for _, row in df.iterrows():
            paid_by = row["paid_by"]
            amount = float(row["amount"])
            try:
                split_with = json.loads(row["split_with"]) if isinstance(row["split_with"], str) else row["split_with"]
            except:
                split_with = []
            all_members = [paid_by] + [m for m in split_with if m != paid_by]
            per_person = amount / len(all_members) if all_members else amount
            balances[paid_by] += amount - per_person
            for m in split_with:
                if m != paid_by:
                    balances[m] -= per_person

        # Simplify debts
        creditors = [(name, amt) for name, amt in balances.items() if amt > 0]
        debtors = [(name, -amt) for name, amt in balances.items() if amt < 0]

        settlements = []
        i, j = 0, 0
        creditors = sorted(creditors, key=lambda x: -x[1])
        debtors = sorted(debtors, key=lambda x: -x[1])

        while i < len(debtors) and j < len(creditors):
            debtor, debt = debtors[i]
            creditor, credit = creditors[j]
            amt = min(debt, credit)
            settlements.append({"from": debtor, "to": creditor, "amount": round(amt, 2)})
            debtors[i] = (debtor, debt - amt)
            creditors[j] = (creditor, credit - amt)
            if debtors[i][1] < 0.01:
                i += 1
            if creditors[j][1] < 0.01:
                j += 1

        return settlements
