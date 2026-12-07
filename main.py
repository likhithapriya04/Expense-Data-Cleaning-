"""
Expense Data Cleaning & Exploratory Analysis
Run: python main.py
"""

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "expenses.csv"
CLEAN_FILE = BASE_DIR / "clean.csv"
TOTALS_FILE = BASE_DIR / "category_totals.csv"
CHART_FILE = BASE_DIR / "expense_chart.png"


def clean_data(data: pd.DataFrame) -> pd.DataFrame:
    """Return a cleaned copy of an expense dataset."""
    required_columns = {"date", "category", "amount", "description"}
    missing_columns = required_columns - set(data.columns)
    if missing_columns:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing_columns))}")

    cleaned = data.copy()
    cleaned = cleaned.drop_duplicates()

    # Convert amounts to numbers; invalid or missing values become NaN.
    cleaned["amount"] = pd.to_numeric(cleaned["amount"], errors="coerce")

    # Negative expenses are invalid for this simple personal-expense dataset.
    cleaned.loc[cleaned["amount"] < 0, "amount"] = float("nan")

    # Replace missing amounts with the median of valid amounts.
    if cleaned["amount"].notna().any():
        median_amount = cleaned["amount"].median()
        cleaned["amount"] = cleaned["amount"].fillna(median_amount)
    else:
        cleaned["amount"] = cleaned["amount"].fillna(0)

    # Keep missing dates visible rather than inventing dates.
    cleaned["date"] = cleaned["date"].fillna("Not provided").astype(str).str.strip()
    cleaned["category"] = cleaned["category"].fillna("Uncategorized").astype(str).str.strip()
    cleaned["description"] = cleaned["description"].fillna("No description").astype(str).str.strip()

    # Standardize empty text fields.
    cleaned.loc[cleaned["category"] == "", "category"] = "Uncategorized"
    cleaned.loc[cleaned["description"] == "", "description"] = "No description"

    return cleaned.reset_index(drop=True)


def analyse_data(cleaned: pd.DataFrame) -> pd.DataFrame:
    """Calculate total expenses for each category."""
    return (
        cleaned.groupby("category", as_index=False)["amount"]
        .sum()
        .rename(columns={"amount": "total_expense"})
        .sort_values("total_expense", ascending=False)
    )


def create_chart(category_totals: pd.DataFrame, output_path: Path = CHART_FILE) -> None:
    """Save a labelled bar chart of category-wise expenses."""
    plt.figure(figsize=(9, 5))
    bars = plt.bar(category_totals["category"], category_totals["total_expense"])
    plt.title("Category-wise Expense Totals")
    plt.xlabel("Expense Category")
    plt.ylabel("Total Expense")
    plt.xticks(rotation=25, ha="right")
    plt.grid(axis="y", linestyle="--", alpha=0.35)
    for bar in bars:
        height = bar.get_height()
        plt.annotate(f"{height:.2f}",
                     (bar.get_x() + bar.get_width() / 2, height),
                     xytext=(0, 4), textcoords="offset points",
                     ha="center", va="bottom", fontsize=8)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


def main() -> None:
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            "expenses.csv was not found. Keep it in the same folder as main.py."
        )

    original = pd.read_csv(INPUT_FILE)
    cleaned = clean_data(original)
    totals = analyse_data(cleaned)

    cleaned.to_csv(CLEAN_FILE, index=False)
    totals.to_csv(TOTALS_FILE, index=False)
    create_chart(totals)

    print("Expense analysis completed successfully.")
    print(f"Original records: {len(original)}")
    print(f"Cleaned records:  {len(cleaned)}")
    print("\nCategory-wise totals:")
    print(totals.to_string(index=False))
    print("\nCreated: clean.csv, category_totals.csv, expense_chart.png")


if __name__ == "__main__":
    main()
