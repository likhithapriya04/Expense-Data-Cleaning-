import unittest
import pandas as pd
from main import clean_data, analyse_data


class TestExpenseCleaning(unittest.TestCase):
    def test_duplicate_rows_are_removed(self):
        data = pd.DataFrame([
            ["2026-11-01", "Food", 100, "Lunch"],
            ["2026-11-01", "Food", 100, "Lunch"],
        ], columns=["date", "category", "amount", "description"])
        result = clean_data(data)
        self.assertEqual(len(result), 1)

    def test_missing_amount_is_filled(self):
        data = pd.DataFrame([
            ["2026-11-01", "Food", 100, "Lunch"],
            ["2026-11-02", "Food", None, "Dinner"],
            ["2026-11-03", "Food", 300, "Snacks"],
        ], columns=["date", "category", "amount", "description"])
        result = clean_data(data)
        self.assertEqual(result.loc[1, "amount"], 200)

    def test_missing_category_is_labelled(self):
        data = pd.DataFrame([
            ["2026-11-01", None, 100, "Expense"],
        ], columns=["date", "category", "amount", "description"])
        result = clean_data(data)
        self.assertEqual(result.loc[0, "category"], "Uncategorized")

    def test_zero_amount_is_allowed_boundary_case(self):
        data = pd.DataFrame([
            ["2026-11-01", "Bills", 0, "Free entry"],
        ], columns=["date", "category", "amount", "description"])
        result = clean_data(data)
        self.assertEqual(result.loc[0, "amount"], 0)

    def test_negative_amount_is_replaced(self):
        data = pd.DataFrame([
            ["2026-11-01", "Food", 100, "Lunch"],
            ["2026-11-02", "Food", -50, "Invalid negative"],
        ], columns=["date", "category", "amount", "description"])
        result = clean_data(data)
        self.assertEqual(result.loc[1, "amount"], 100)

    def test_category_totals(self):
        data = pd.DataFrame([
            ["2026-11-01", "Food", 100, "Lunch"],
            ["2026-11-02", "Transport", 50, "Bus"],
            ["2026-11-03", "Food", 25, "Snacks"],
        ], columns=["date", "category", "amount", "description"])
        totals = analyse_data(clean_data(data)).set_index("category")
        self.assertEqual(totals.loc["Food", "total_expense"], 125)


if __name__ == "__main__":
    unittest.main()
