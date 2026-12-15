"""
Python Idiom Drills for JavaScript developers
=============================================

How to use
----------
1. Each drill shows the JavaScript you'd normally write, then asks for the
   Pythonic version. Replace `raise NotImplementedError` with your answer.
2. Run the file:   python idiom_drills.py
   It prints PASS / FAIL / TODO for every drill, so you can work in any order.
3. Run one section only:   python idiom_drills.py comprehensions
4. Rule of thumb: if your answer has a manual index counter or an empty list
   you append to in a loop, there is probably a more Pythonic way.

Sections: comprehensions, unpacking, dicts, strings, sorting, collections,
          functions, classes, errors, iteration, async
"""

from __future__ import annotations

import asyncio
import sys
from collections import Counter, defaultdict
from collections.abc import Iterator
from dataclasses import dataclass, field  # noqa: F401  (you'll need these)
from itertools import chain, groupby, islice  # noqa: F401
from typing import Any

# Shared sample data -------------------------------------------------------

TRANSACTIONS = [
    {
        "id": 1,
        "merchant": "Uber",
        "amount": -2500,
        "currency": "NGN",
        "category": "transport",
    },
    {
        "id": 2,
        "merchant": "Salary",
        "amount": 450000,
        "currency": "NGN",
        "category": "income",
    },
    {
        "id": 3,
        "merchant": "Netflix",
        "amount": -1200,
        "currency": "GBP",
        "category": "entertainment",
    },
    {
        "id": 4,
        "merchant": "Bolt",
        "amount": -1800,
        "currency": "NGN",
        "category": "transport",
    },
    {
        "id": 5,
        "merchant": "Spotify",
        "amount": -999,
        "currency": "GBP",
        "category": "entertainment",
    },
    {
        "id": 6,
        "merchant": "Shoprite",
        "amount": -15400,
        "currency": "NGN",
        "category": "groceries",
    },
]
# amounts are integer minor units (kobo / pence), like in Strait


# ==========================================================================
# 1. COMPREHENSIONS  (map / filter / reduce)
# ==========================================================================


def drill_01_squares(nums: list[int]) -> list[int]:
    """
    JS:  nums.map(n => n * n)
    Task: return the squares using a list comprehension.
    """
    return [n * n for n in nums]


def drill_02_spending(txns: list[dict]) -> list[int]:
    """
    JS:  txns.filter(t => t.amount < 0).map(t => -t.amount)
    Task: positive spend amounts, in one list comprehension.
    """
    return [-t["amount"] for t in txns if t["amount"] < 0]


def drill_03_total_spent(txns: list[dict]) -> int:
    """
    JS:  txns.filter(t => t.amount < 0).reduce((s, t) => s - t.amount, 0)
    Task: total spent as a positive number. Use sum() with a generator
    expression, not reduce.
    """
    return sum(-t["amount"] for t in txns if t["amount"] < 0)


def drill_04_id_lookup(txns: list[dict]) -> dict[int, str]:
    """
    JS:  Object.fromEntries(txns.map(t => [t.id, t.merchant]))
    Task: {id: merchant} with a dict comprehension.
    """
    return {t["id"]: t["merchant"] for t in txns}


def drill_05_unique_currencies(txns: list[dict]) -> set[str]:
    """
    JS:  new Set(txns.map(t => t.currency))
    Task: set comprehension.
    """
    return {t["currency"] for t in txns}


def drill_06_flatten(nested: list[list[int]]) -> list[int]:
    """
    JS:  nested.flat()
    Task: flatten one level with a nested comprehension
    (bonus: also try itertools.chain.from_iterable).
    """
    return list(chain.from_iterable(nested))


# ==========================================================================
# 2. UNPACKING  (destructuring)
# ==========================================================================


def drill_07_first_and_rest(items: list[Any]) -> tuple[Any, list[Any]]:
    """
    JS:  const [first, ...rest] = items; return [first, rest]
    Task: star-unpacking in one line.
    """
    first, *rest = items
    return (first, rest)


def drill_08_swap(a: int, b: int) -> tuple[int, int]:
    """
    JS:  [a, b] = [b, a]
    Task: swap without a temp variable, return (a, b).
    """
    a, b = b, a
    return (a, b)


def drill_09_pairs_to_dict(keys: list[str], values: list[Any]) -> dict[str, Any]:
    """
    JS:  Object.fromEntries(keys.map((k, i) => [k, values[i]]))
    Task: use zip, no index.
    """
    return dict(zip(keys, values))


def drill_10_merge_settings(defaults: dict, overrides: dict) -> dict:
    """
    JS:  { ...defaults, ...overrides }
    Task: merge into a NEW dict (try the | operator). Don't mutate inputs.
    """

    merged = defaults | overrides
    return merged


# ==========================================================================
# 3. DICTS  (objects)
# ==========================================================================


def drill_11_safe_get(user: dict) -> str:
    """
    JS:  user.nickname ?? "anonymous"
    Task: return nickname or "anonymous" without try/except or `in`.
    """
    return user.get("nickname", "anonymous")


def drill_12_iterate_items(prices: dict[str, int]) -> list[str]:
    """
    JS:  Object.entries(prices).map(([k, v]) => `${k}=${v}`)
    Task: return ["a=1", ...] using .items() and an f-string.
    """
    return [f"{key}={value}" for key, value in prices.items()]


def drill_13_invert(d: dict[str, str]) -> dict[str, str]:
    """
    JS:  Object.fromEntries(Object.entries(d).map(([k, v]) => [v, k]))
    Task: swap keys and values in one dict comprehension.
    """
    return {value: key for key, value in d.items()}


# ==========================================================================
# 4. STRINGS
# ==========================================================================


def drill_14_format_money(minor: int, currency: str) -> str:
    """
    JS:  `${currency} ${(minor / 100).toLocaleString("en-GB", {minimumFractionDigits: 2})}`
    Task: 123456, "NGN" -> "NGN 1,234.56". Use an f-string with a format spec.
    """
    return f"{currency} {minor / 100:,.2f}"


def drill_15_mask_card(number: str) -> str:
    """
    JS:  "•••• " + number.slice(-4)
    Task: "4242424242424242" -> "•••• 4242" using slicing.
    """
    return f"•••• {number[-4:]}"


def drill_16_slugify(title: str) -> str:
    """
    JS:  title.trim().toLowerCase().split(/\\s+/).join("-")
    Task: "  Send Money Abroad " -> "send-money-abroad" (str methods, no regex).
    """
    return title.strip().lower().replace(" ", "-")


# ==========================================================================
# 5. SORTING
# ==========================================================================


def drill_17_sort_by_amount(txns: list[dict]) -> list[int]:
    """
    JS:  [...txns].sort((a, b) => a.amount - b.amount).map(t => t.id)
    Task: return ids sorted by amount ascending, using sorted(key=...).
    """
    return [txn["id"] for txn in sorted(txns, key=lambda txn: txn["amount"])]


def drill_18_top_two_spends(txns: list[dict]) -> list[str]:
    """
    Task: merchants of the two biggest spends (most negative amounts),
    biggest first. Hint: sorted + slicing, or heapq.nsmallest.
    """
    return [txn["merchant"] for txn in sorted(txns, key=lambda txn: txn["amount"])[:2]]


def drill_19_multi_key_sort(txns: list[dict]) -> list[int]:
    """
    Task: ids sorted by currency A-Z, then amount descending.
    Hint: key can return a tuple.
    """
    return [
        txn["id"]
        for txn in sorted(txns, key=lambda txn: (txn["currency"], -txn["amount"]))
    ]


# ==========================================================================
# 6. COLLECTIONS  (Counter, defaultdict, groupby)
# ==========================================================================


def drill_20_count_categories(txns: list[dict]) -> dict[str, int]:
    """
    JS:  txns.reduce((acc, t) => ({...acc, [t.category]: (acc[t.category] || 0) + 1}), {})
    Task: use collections.Counter. Return a plain dict.
    """
    return dict(Counter(txn["category"] for txn in txns))


def drill_21_group_by_currency(txns: list[dict]) -> dict[str, list[int]]:
    """
    JS:  Object.groupBy(txns, t => t.currency)  (then map to ids)
    Task: {currency: [ids]} using defaultdict(list). Return a plain dict.
    """
    grouped = defaultdict(list)
    for txn in txns:
        grouped[txn["currency"]].append(txn["id"])
    return dict(grouped)


def drill_22_spend_per_category(txns: list[dict]) -> dict[str, int]:
    """
    Task: positive total spent per category (ignore income), with defaultdict(int).
    """
    spend_per_category = defaultdict(int)
    for txn in txns:
        if txn["amount"] < 0:
            spend_per_category[txn["category"]] += -txn["amount"]
    return dict(spend_per_category)


# ==========================================================================
# 7. FUNCTIONS
# ==========================================================================


def drill_23_greet(name: str, *, greeting: str = "Hello") -> str:
    """
    JS:  function greet(name, { greeting = "Hello" } = {})
    Task: greeting is keyword-only (see the `*`). Return "Hello, Ada!".
    """
    return f"{greeting}, {name}!"


def drill_24_append_safely(item: Any, bucket: list | None = None) -> list:
    """
    Classic Python trap: `def f(item, bucket=[])` shares ONE list across calls.
    Task: append item to bucket, creating a fresh list when bucket is None.
    """
    if bucket is None:
        bucket = []
    bucket.append(item)
    return bucket


def drill_25_total(*amounts: int, **options: Any) -> int:
    """
    JS:  function total(...amounts) { ... }   plus an options object
    Task: sum amounts; if options.get("absolute") is True, sum absolute values.
    """
    if options.get("absolute") is True:
        return sum(abs(a) for a in amounts)
    return sum(amounts)


def drill_26_make_multiplier(factor: int):
    """
    JS:  const makeMultiplier = f => n => n * f
    Task: return a lambda (closure) that multiplies by factor.
    """
    return lambda x: x * factor


# ==========================================================================
# 8. CLASSES  (dataclasses vs JS classes / TS interfaces)
# ==========================================================================

# Drill 27: define a dataclass named `Money` with fields
#   amount: int   (minor units)
#   currency: str
# and a method `formatted(self) -> str` returning e.g. "GBP 12.00".
# Make it frozen (immutable), like a value object.
# Replace the placeholder below with your dataclass.


@dataclass(frozen=True)
class Money:
    amount: int
    currency: str

    def formatted(self) -> str:
        return f"{self.currency} {self.amount / 100:,.2f}"


def drill_27_money() -> str:
    """Task: return Money(1200, "GBP").formatted() once Money exists."""
    if Money is None:
        raise NotImplementedError
    return Money(1200, "GBP").formatted()


# ==========================================================================
# 9. ERRORS & CONTEXT MANAGERS
# ==========================================================================


class InsufficientFunds(Exception):
    """Custom error, like `class InsufficientFunds extends Error` in JS."""


def drill_28_withdraw(balance: int, amount: int) -> int:
    """
    Task: return the new balance, or raise InsufficientFunds if amount > balance.
    """
    if amount > balance:
        raise InsufficientFunds
    return balance - amount


def drill_29_parse_amount(text: str) -> int | None:
    """
    JS:  const n = Number(text); return Number.isNaN(n) ? null : n
    Task: int(text), returning None on ValueError (try/except).
    """
    try:
        return int(text)
    except ValueError:
        return None


def drill_30_count_lines(path: str) -> int:
    """
    JS:  fs.readFileSync(path, "utf8").split("\\n").length
    Task: count lines using `with open(...)` so the file always closes.
    """
    with open(path, "r", encoding="utf-8") as file:
        return sum(1 for _ in file)


# ==========================================================================
# 10. ITERATION  (enumerate, zip, generators)
# ==========================================================================


def drill_31_numbered(items: list[str]) -> list[str]:
    """
    JS:  items.map((x, i) => `${i + 1}. ${x}`)
    Task: use enumerate(start=1).
    """
    return [f"{index}. {item}" for index, item in enumerate(items, start=1)]


def drill_32_pairwise_diff(nums: list[int]) -> list[int]:
    """
    Task: differences between neighbours: [1, 4, 9] -> [3, 5].
    Hint: zip(nums, nums[1:]).
    """
    return [abs(x - y) for x, y in zip(nums, nums[1:])]


def drill_33_evens_forever() -> Iterator[int]:
    """
    JS:  function* evens() { let n = 0; while (true) { yield n; n += 2 } }
    Task: write a generator with `yield`. The test takes the first 5.
    """
    n = 0
    while True:
        yield n
        n += 2


def drill_34_chunks(items: list[Any], size: int) -> list[list[Any]]:
    """
    Task: split into chunks: ([1,2,3,4,5], 2) -> [[1,2],[3,4],[5]].
    Hint: range with a step + slicing, in a comprehension.
    """
    return [items[start : start + size] for start in range(0, len(items), size)]


def drill_35_any_all(txns: list[dict]) -> tuple[bool, bool]:
    """
    JS:  [txns.some(t => t.amount > 0), txns.every(t => t.currency.length === 3)]
    Task: use any() and all() with generator expressions.
    """
    return (
        any(txn["amount"] > 0 for txn in txns),
        all(len(txn["currency"]) == 3 for txn in txns),
    )


# ==========================================================================
# 11. ASYNC  (Promises -> asyncio)
# ==========================================================================


async def fake_fetch_rate(currency: str) -> float:
    """Pretend network call. Don't change this."""
    await asyncio.sleep(0.05)
    return {"GBP": 1940.0, "USD": 1530.0, "EUR": 1660.0}.get(currency, 0.0)


async def drill_36_fetch_all(currencies: list[str]) -> dict[str, float]:
    """
    JS:  const rates = await Promise.all(currencies.map(fetchRate))
    Task: fetch all rates CONCURRENTLY with asyncio.gather, return {currency: rate}.
    (The test fails if it takes as long as fetching them one by one.)
    """
    rates = await asyncio.gather(
        *(fake_fetch_rate(currency) for currency in currencies)
    )

    return dict(zip(currencies, rates))


async def drill_37_with_timeout(currency: str) -> float | None:
    """
    JS:  Promise.race([fetchRate(c), timeout(10)])
    Task: return the rate, or None if it takes longer than 0.01 seconds.
    Hint: asyncio.wait_for + except TimeoutError.
    """
    try:
        return await asyncio.wait_for(
            fake_fetch_rate(currency),
            timeout=0.01,
        )
    except TimeoutError:
        return None


# ==========================================================================
# Test runner: no need to edit below this line
# ==========================================================================


def _tests() -> list[tuple[str, str, Any]]:
    import os
    import tempfile
    import time

    def tmp_file() -> str:
        f = tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt")
        f.write("line one\nline two\nline three\n")
        f.close()
        return f.name

    def check_append():
        a = drill_24_append_safely(1)
        b = drill_24_append_safely(2)
        return a == [1] and b == [2]

    def check_withdraw():
        if drill_28_withdraw(100, 30) != 70:
            return False
        try:
            drill_28_withdraw(10, 30)
        except InsufficientFunds:
            return True
        return False

    def check_gather():
        start = time.perf_counter()
        result = asyncio.run(drill_36_fetch_all(["GBP", "USD", "EUR"]))
        elapsed = time.perf_counter() - start
        return (
            result == {"GBP": 1940.0, "USD": 1530.0, "EUR": 1660.0} and elapsed < 0.12
        )

    def check_merge():
        d, o = {"theme": "light", "lang": "en"}, {"theme": "dark"}
        out = drill_10_merge_settings(d, o)
        return out == {"theme": "dark", "lang": "en"} and d == {
            "theme": "light",
            "lang": "en",
        }

    def check_lines():
        path = tmp_file()
        try:
            return drill_30_count_lines(path) == 3
        finally:
            os.remove(path)

    T = TRANSACTIONS
    return [
        (
            "comprehensions",
            "01 squares",
            lambda: drill_01_squares([1, 2, 3]) == [1, 4, 9],
        ),
        (
            "comprehensions",
            "02 spending",
            lambda: drill_02_spending(T) == [2500, 1200, 1800, 999, 15400],
        ),
        ("comprehensions", "03 total spent", lambda: drill_03_total_spent(T) == 21899),
        (
            "comprehensions",
            "04 id lookup",
            lambda: (
                drill_04_id_lookup(T)[3] == "Netflix"
                and len(drill_04_id_lookup(T)) == 6
            ),
        ),
        (
            "comprehensions",
            "05 unique currencies",
            lambda: drill_05_unique_currencies(T) == {"NGN", "GBP"},
        ),
        (
            "comprehensions",
            "06 flatten",
            lambda: drill_06_flatten([[1, 2], [3], []]) == [1, 2, 3],
        ),
        (
            "unpacking",
            "07 first and rest",
            lambda: drill_07_first_and_rest([1, 2, 3]) == (1, [2, 3]),
        ),
        ("unpacking", "08 swap", lambda: drill_08_swap(1, 2) == (2, 1)),
        (
            "unpacking",
            "09 pairs to dict",
            lambda: drill_09_pairs_to_dict(["a", "b"], [1, 2]) == {"a": 1, "b": 2},
        ),
        ("unpacking", "10 merge settings", check_merge),
        (
            "dicts",
            "11 safe get",
            lambda: (
                drill_11_safe_get({}) == "anonymous"
                and drill_11_safe_get({"nickname": "Ada"}) == "Ada"
            ),
        ),
        (
            "dicts",
            "12 iterate items",
            lambda: drill_12_iterate_items({"a": 1, "b": 2}) == ["a=1", "b=2"],
        ),
        (
            "dicts",
            "13 invert",
            lambda: (
                drill_13_invert({"NG": "NGN", "GB": "GBP"})
                == {"NGN": "NG", "GBP": "GB"}
            ),
        ),
        (
            "strings",
            "14 format money",
            lambda: drill_14_format_money(123456, "NGN") == "NGN 1,234.56",
        ),
        (
            "strings",
            "15 mask card",
            lambda: drill_15_mask_card("4242424242424242") == "•••• 4242",
        ),
        (
            "strings",
            "16 slugify",
            lambda: drill_16_slugify("  Send Money Abroad ") == "send-money-abroad",
        ),
        (
            "sorting",
            "17 sort by amount",
            lambda: drill_17_sort_by_amount(T) == [6, 1, 4, 3, 5, 2],
        ),
        (
            "sorting",
            "18 top two spends",
            lambda: drill_18_top_two_spends(T) == ["Shoprite", "Uber"],
        ),
        (
            "sorting",
            "19 multi-key sort",
            lambda: drill_19_multi_key_sort(T) == [5, 3, 2, 4, 1, 6],
        ),
        (
            "collections",
            "20 count categories",
            lambda: (
                drill_20_count_categories(T)
                == {"transport": 2, "income": 1, "entertainment": 2, "groceries": 1}
            ),
        ),
        (
            "collections",
            "21 group by currency",
            lambda: (
                drill_21_group_by_currency(T) == {"NGN": [1, 2, 4, 6], "GBP": [3, 5]}
            ),
        ),
        (
            "collections",
            "22 spend per category",
            lambda: (
                drill_22_spend_per_category(T)
                == {"transport": 4300, "entertainment": 2199, "groceries": 15400}
            ),
        ),
        (
            "functions",
            "23 keyword-only arg",
            lambda: (
                drill_23_greet("Ada") == "Hello, Ada!"
                and drill_23_greet("Ada", greeting="Hi") == "Hi, Ada!"
            ),
        ),
        ("functions", "24 mutable default trap", check_append),
        (
            "functions",
            "25 *args / **kwargs",
            lambda: (
                drill_25_total(1, -2, 3) == 2
                and drill_25_total(1, -2, 3, absolute=True) == 6
            ),
        ),
        ("functions", "26 closure", lambda: drill_26_make_multiplier(3)(5) == 15),
        ("classes", "27 frozen dataclass", lambda: drill_27_money() == "GBP 12.00"),
        ("errors", "28 custom exception", check_withdraw),
        (
            "errors",
            "29 try/except",
            lambda: (
                drill_29_parse_amount("42") == 42
                and drill_29_parse_amount("abc") is None
            ),
        ),
        ("errors", "30 with open", check_lines),
        (
            "iteration",
            "31 enumerate",
            lambda: drill_31_numbered(["a", "b"]) == ["1. a", "2. b"],
        ),
        (
            "iteration",
            "32 pairwise diff",
            lambda: drill_32_pairwise_diff([1, 4, 9]) == [3, 5],
        ),
        (
            "iteration",
            "33 generator",
            lambda: list(islice(drill_33_evens_forever(), 5)) == [0, 2, 4, 6, 8],
        ),
        (
            "iteration",
            "34 chunks",
            lambda: drill_34_chunks([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]],
        ),
        ("iteration", "35 any / all", lambda: drill_35_any_all(T) == (True, True)),
        ("async", "36 asyncio.gather", check_gather),
        (
            "async",
            "37 timeout",
            lambda: asyncio.run(drill_37_with_timeout("GBP")) is None,
        ),
    ]


def main() -> None:
    only = sys.argv[1].lower() if len(sys.argv) > 1 else None
    counts = {"PASS": 0, "FAIL": 0, "TODO": 0}
    current = None
    for section, name, test in _tests():
        if only and section != only:
            continue
        if section != current:
            print(f"\n{section.upper()}")
            current = section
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
    total = sum(counts.values())
    print(
        f"\n{counts['PASS']}/{total} passing · {counts['FAIL']} failing · {counts['TODO']} to do"
    )


if __name__ == "__main__":
    main()
