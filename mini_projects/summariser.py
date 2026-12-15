"""
Mini project 1: Transaction summariser
======================================

Read a CSV of transactions (like a bank export from Strait), skip the bad rows
with a clear message, and print a spending report.

Run the tests:   python summariser.py --test
Run the report:  python summariser.py transactions.csv
                 python summariser.py transactions.csv --currency GBP

What you practise: dataclasses, type hints, csv, Decimal for money,
defaultdict / Counter, sorting with key=, f-string formatting, argparse.

Rules of the game
-----------------
- Money is stored as an INTEGER number of minor units (kobo, pence, cents),
  never as a float. "-15400.50" becomes -1540050. Use decimal.Decimal to convert.
- Negative amounts are spending, positive amounts are income.
- A bad row must not crash the program: skip it and record an error string
  like "line 14: bad amount 'not-a-number'". Line numbers count the header as
  line 1, so the first data row is line 2.
- transactions.csv contains 3 deliberately broken rows. Find them!

Suggested order: Transaction -> parse_amount -> load_transactions ->
spend_by_category -> totals_by_currency -> top_merchants -> monthly_spend ->
format_money -> main. Run the tests after each one.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

SUPPORTED_CURRENCIES = {"NGN", "GBP", "USD", "EUR"}


# --------------------------------------------------------------------------
# Step 1: the data model
# --------------------------------------------------------------------------
# Define a FROZEN dataclass named Transaction with these fields, in order:
#   date: date
#   merchant: str
#   amount_minor: int      (e.g. -1540050 for -15,400.50)
#   currency: str          (upper case, e.g. "NGN")
#   category: str          (empty category in the CSV becomes "uncategorised")


@dataclass(frozen=True)
class Transaction:
    date: date
    merchant: str
    amount_minor: int
    currency: str
    category: str


# --------------------------------------------------------------------------
# Step 2: parsing
# --------------------------------------------------------------------------


def parse_amount(text: str) -> int:
    """
    "-15400.50" -> -1540050,  "250.00" -> 25000,  " 12.99 " -> 1299.
    Raise ValueError (with a helpful message) if the text isn't a number.
    Hint: Decimal("abc") raises decimal.InvalidOperation, not ValueError.
    """
    try:
        parsed_amount = int(Decimal(text.strip()) * 100)
    except InvalidOperation as exc:
        raise ValueError(f"Invalid amount: {text!r}") from exc
    return parsed_amount


def load_transactions(path: str | Path) -> tuple[list, list[str]]:
    """
    Return (transactions, errors).
    - Use csv.DictReader and enumerate(..., start=2) for line numbers.
    - Parse the date with date.fromisoformat (it raises ValueError for 2026-11-31).
    - Reject currencies not in SUPPORTED_CURRENCIES.
    - Strip whitespace; empty category -> "uncategorised".
    - One `try/except ValueError` per row: bad rows go into errors, good rows into transactions.
    """
    transactions = []
    errors = []

    with open(path, "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        for line_number, row in enumerate(reader, start=2):
            try:
                transaction_date = date.fromisoformat(row["date"].strip())
                merchant = row["merchant"].strip()

                amount_minor = parse_amount(row["amount"])

                currency = row["currency"].strip().upper()

                if currency not in SUPPORTED_CURRENCIES:
                    raise ValueError(f"unsupported currency {currency!r}")

                category = row["category"].strip() or "uncategorised"
                transaction = Transaction(
                    transaction_date, merchant, amount_minor, currency, category
                )
                transactions.append(transaction)

            except ValueError as exc:
                errors.append(f"line {line_number}: {exc}")

    return transactions, errors


# --------------------------------------------------------------------------
# Step 3: summaries (all amounts returned as POSITIVE minor units)
# --------------------------------------------------------------------------


def spend_by_category(txns: list, currency: str) -> dict[str, int]:
    """
    Total spending per category for one currency (ignore income),
    sorted biggest first. Hint: defaultdict(int), then sorted(..., key=..., reverse=True).
    """
    spend_dict = defaultdict(int)

    for txn in txns:
        if txn.currency == currency and txn.amount_minor < 0:
            spend_dict[txn.category] += abs(txn.amount_minor)
    return dict(sorted(spend_dict.items(), key=lambda x: x[1], reverse=True))


def totals_by_currency(txns: list) -> dict[str, dict[str, int]]:
    """
    {"NGN": {"income": 90000000, "spent": 13830050, "net": 76169950}, ...}
    income and spent are positive; net = income - spent.
    """
    totals_dict = defaultdict(lambda: {"income": 0, "spent": 0})

    for txn in txns:
        if txn.amount_minor >= 0:
            totals_dict[txn.currency]["income"] += txn.amount_minor
        else:
            totals_dict[txn.currency]["spent"] += abs(txn.amount_minor)

    for summary in totals_dict.values():
        summary["net"] = summary["income"] - summary["spent"]

    return dict(totals_dict)


def top_merchants(txns: list, currency: str, n: int = 3) -> list[tuple[str, int]]:
    """
    The n merchants you spent most with, as [(merchant, total), ...], biggest first.
    Hint: Counter has a method that does exactly this.
    """
    merchant_totals = Counter()
    for txn in txns:
        if txn.currency == currency and txn.amount_minor < 0:
            merchant_totals[txn.merchant] += abs(txn.amount_minor)
    return merchant_totals.most_common(n)


def monthly_spend(txns: list, currency: str) -> dict[str, int]:
    """
    {"2026-10": 6615050, "2026-11": 7215000}, sorted by month.
    Hint: a date's .strftime("%Y-%m").
    """
    monthly = defaultdict(int)

    for txn in txns:
        if txn.currency == currency and txn.amount_minor < 0:
            month = txn.date.strftime("%Y-%m")
            monthly[month] += abs(txn.amount_minor)

    return dict(sorted(monthly.items()))


def format_money(minor: int, currency: str) -> str:
    """1540050, "NGN" -> "NGN 15,400.50"  (you did this in drill 14)."""
    return f"{currency} {minor / 100:,.2f}"


# --------------------------------------------------------------------------
# Step 4: the report
# --------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> None:
    """
    Use argparse: a positional `path` and an optional `--currency` (default NGN).
    Print something like:

        Loaded 26 transactions (3 skipped)
          line 14: bad amount 'not-a-number'
          ...

        NGN summary
          Income   NGN 900,000.00
          Spent    NGN 138,300.50
          Net      NGN 761,699.50

        Spending by category
          groceries       NGN 56,450.50
          ...

        Top merchants
          1. Shoprite     NGN 56,450.50
          ...

        By month
          2026-10   NGN 66,150.50
          2026-11   NGN 72,150.00

    Tip: f"{name:<14}" pads text to 14 characters so columns line up.
    """
    parser = argparse.ArgumentParser(
        description="Summarise transactions from a CSV file."
    )

    parser.add_argument(
        "path",
        type=Path,
        help="Path to the transactions CSV file.",
    )

    parser.add_argument(
        "--currency",
        choices=sorted(SUPPORTED_CURRENCIES),
        default="NGN",
        help="Currency to use for the spending report.",
    )

    args = parser.parse_args(argv)

    txns, errors = load_transactions(args.path)
    currency = args.currency

    print(f"loaded {len(txns)} transactions ({len(errors)} skipped)")

    for error in errors:
        print(f"  {error}")

    totals = totals_by_currency(txns)
    summary = totals.get(
        currency,
        {
            "income": 0,
            "spent": 0,
            "net": 0,
        },
    )

    print(f"\n{currency} summary")
    print(f"  Income   {format_money(summary['income'], currency)}")
    print(f"  Spent    {format_money(summary['spent'], currency)}")
    print(f"  Net      {format_money(summary['net'], currency)}")

    print("\nSpending by category")
    categories = spend_by_category(txns, currency)

    for category, amount in categories.items():
        print(f"  {category:<14} {format_money(amount, currency)}")

    print("\nTop merchants")
    merchants = top_merchants(txns, currency)

    for index, (merchant, amount) in enumerate(merchants, start=1):
        print(f"  {index}. {merchant:<14} {format_money(amount, currency)}")

    print("\nBy month")
    months = monthly_spend(txns, currency)

    for month, amount in months.items():
        print(f"  {month:<10} {format_money(amount, currency)}")


# ==========================================================================
# Tests: no need to edit below this line
# ==========================================================================


def _run_tests() -> None:
    here = Path(__file__).parent
    csv_path = here / "transactions.csv"

    def load():
        return load_transactions(csv_path)

    def check_dataclass():
        if Transaction is None:
            raise NotImplementedError
        t = Transaction(date(2026, 1, 1), "Uber", -2500, "NGN", "transport")
        try:
            t.amount_minor = 0  # pyright: ignore[reportAttributeAccessIssue]
        except Exception:
            return t.merchant == "Uber"
        return False  # it should be frozen

    def check_parse_errors():
        try:
            parse_amount("abc")
        except ValueError:
            return True
        return False

    def check_errors():
        _, errors = load()
        return (
            len(errors) == 3
            and errors[0].startswith("line 14")
            and errors[1].startswith("line 24")
            and errors[2].startswith("line 25")
        )

    def check_uncategorised():
        txns, _ = load()
        jumia = [t for t in txns if t.merchant == "Jumia"]
        return len(jumia) == 1 and jumia[0].category == "uncategorised"

    tests = [
        ("01 Transaction is a frozen dataclass", check_dataclass),
        (
            "02 parse_amount converts to minor units",
            lambda: (
                parse_amount("-15400.50") == -1540050
                and parse_amount("250.00") == 25000
                and parse_amount(" 12.99 ") == 1299
            ),
        ),
        ("03 parse_amount raises ValueError on junk", check_parse_errors),
        ("04 load_transactions keeps 26 good rows", lambda: len(load()[0]) == 26),
        ("05 load_transactions reports the 3 bad rows", check_errors),
        ("06 empty category -> 'uncategorised'", check_uncategorised),
        ("07 dates are date objects", lambda: load()[0][0].date == date(2026, 10, 1)),
        (
            "08 spend_by_category (NGN), biggest first",
            lambda: (
                list(spend_by_category(load()[0], "NGN").items())
                == [
                    ("groceries", 5645050),
                    ("utilities", 3400000),
                    ("uncategorised", 2750000),
                    ("transport", 1235000),
                    ("food", 800000),
                ]
            ),
        ),
        (
            "09 spend_by_category (USD)",
            lambda: (
                spend_by_category(load()[0], "USD")
                == {"shopping": 3450, "education": 1499, "cloud": 320}
            ),
        ),
        (
            "10 totals_by_currency",
            lambda: (
                totals_by_currency(load()[0])
                == {
                    "NGN": {"income": 90000000, "spent": 13830050, "net": 76169950},
                    "GBP": {"income": 0, "spent": 4796, "net": -4796},
                    "USD": {"income": 55000, "spent": 5269, "net": 49731},
                }
            ),
        ),
        (
            "11 top_merchants",
            lambda: (
                top_merchants(load()[0], "NGN")
                == [
                    ("Shoprite", 5645050),
                    ("Ikeja Electric", 3000000),
                    ("Jumia", 2750000),
                ]
            ),
        ),
        (
            "12 monthly_spend",
            lambda: (
                monthly_spend(load()[0], "NGN")
                == {"2026-10": 6615050, "2026-11": 7215000}
            ),
        ),
        (
            "13 format_money",
            lambda: (
                format_money(1540050, "NGN") == "NGN 15,400.50"
                and format_money(4796, "GBP") == "GBP 47.96"
            ),
        ),
    ]

    counts = {"PASS": 0, "FAIL": 0, "TODO": 0}
    for name, test in tests:
        try:
            status = "PASS" if test() else "FAIL"
        except NotImplementedError:
            status = "TODO"
        except Exception as exc:  # show the error so you can debug
            status = "FAIL"
            name = f"{name}  ({type(exc).__name__}: {exc})"
        counts[status] += 1
        icon = {"PASS": "✅", "FAIL": "❌", "TODO": "⬜"}[status]
        print(f"  {icon} {status}  {name}")
    print(
        f"\n{counts['PASS']}/{len(tests)} passing · {counts['FAIL']} failing · {counts['TODO']} to do"
    )
    if counts["PASS"] == len(tests):
        print("All green. Now run:  python summariser.py transactions.csv")


if __name__ == "__main__":
    if "--test" in sys.argv:
        _run_tests()
    else:
        main()
