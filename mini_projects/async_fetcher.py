"""
Mini project 2: Async exchange-rate fetcher
===========================================

Fetch exchange rates for several currencies AT THE SAME TIME, cope with slow
and flaky responses, then convert your spending from the summariser into one
NGN total.

Run the tests:   python async_fetcher.py --test
Run it:          python async_fetcher.py transactions.csv

What you practise: async/await, asyncio.gather (Python's Promise.all),
asyncio.wait_for (timeouts), retries with exponential backoff, limiting
concurrency with asyncio.Semaphore, and handling errors without crashing.
These are exactly the patterns you'll use for LLM API calls from Month 1 on.

The fake API
------------
FakeRateAPI below pretends to be a network service, so you can practise
without the internet or an API key. It can be told to be slow or to fail the
first N times for a currency, and it records how many calls you made and how
many ran at once. Don't edit it. Once your tests pass, the stretch goal swaps
it for a real API.

A rate means "NGN per 1 unit": GBP -> 1940.0 means 1 GBP = 1,940 NGN.

Suggested order: fetch_rate -> fetch_with_retry -> fetch_all ->
convert_to_ngn -> main. Run the tests after each one.
"""

from __future__ import annotations

import asyncio
import sys
import time  # noqa: F401
from pathlib import Path


# --------------------------------------------------------------------------
# The fake API: don't edit
# --------------------------------------------------------------------------

class FakeRateAPI:
    RATES = {"NGN": 1.0, "GBP": 1940.0, "USD": 1530.0, "EUR": 1660.0,
             "CAD": 1110.0, "GHS": 98.0}

    def __init__(self, latency: float = 0.05, slow: dict[str, float] | None = None,
                 failures: dict[str, int] | None = None) -> None:
        self.latency = latency               # seconds per call
        self.slow = slow or {}               # currency -> custom latency
        self.failures = dict(failures or {})  # currency -> how many calls fail before success
        self.calls: dict[str, int] = {}      # currency -> number of calls made
        self.in_flight = 0
        self.max_in_flight = 0               # most calls running at the same time

    async def get_rate(self, currency: str) -> float:
        """Raises KeyError for an unknown currency, ConnectionError for a flaky failure."""
        self.calls[currency] = self.calls.get(currency, 0) + 1
        self.in_flight += 1
        self.max_in_flight = max(self.max_in_flight, self.in_flight)
        try:
            await asyncio.sleep(self.slow.get(currency, self.latency))
            if currency not in self.RATES:
                raise KeyError(f"unknown currency {currency!r}")
            if self.failures.get(currency, 0) > 0:
                self.failures[currency] -= 1
                raise ConnectionError(f"network blip fetching {currency}")
            return self.RATES[currency]
        finally:
            self.in_flight -= 1


# --------------------------------------------------------------------------
# Step 1: one call with a timeout
# --------------------------------------------------------------------------

async def fetch_rate(api: FakeRateAPI, currency: str, timeout: float = 0.5) -> float:
    """
    JS:  Promise.race([api.getRate(c), timeout(500)])
    Return the rate, letting TimeoutError propagate if the call takes longer than `timeout`.
    Hint: asyncio.wait_for.
    """
    raise NotImplementedError


# --------------------------------------------------------------------------
# Step 2: retries with exponential backoff
# --------------------------------------------------------------------------

async def fetch_with_retry(api: FakeRateAPI, currency: str, retries: int = 3,
                           base_delay: float = 0.01, timeout: float = 0.5) -> float:
    """
    Call fetch_rate; on ConnectionError or TimeoutError, wait and try again.
    - `retries` is how many EXTRA attempts after the first (so retries=3 means up to 4 calls).
    - Wait base_delay, then 2x, then 4x... between attempts (asyncio.sleep, never time.sleep).
    - Do NOT retry KeyError: an unknown currency won't fix itself. Let it propagate.
    - If every attempt fails, re-raise the last error.
    """
    raise NotImplementedError


# --------------------------------------------------------------------------
# Step 3: many calls at once, but not too many
# --------------------------------------------------------------------------

async def fetch_all(api: FakeRateAPI, currencies: list[str],
                    max_concurrency: int = 3) -> tuple[dict[str, float], dict[str, str]]:
    """
    Fetch every currency concurrently using fetch_with_retry.
    Return (rates, errors):
      rates  = {"GBP": 1940.0, ...} for the ones that worked
      errors = {"XYZ": "KeyError: ...", ...} for the ones that didn't
    - At most `max_concurrency` calls may run at once: use asyncio.Semaphore.
    - One failure must not cancel the others. Either catch inside a helper
      coroutine, or look up asyncio.gather(..., return_exceptions=True).
    """
    raise NotImplementedError


# --------------------------------------------------------------------------
# Step 4: put it together with the summariser
# --------------------------------------------------------------------------

def convert_to_ngn(spent_minor: dict[str, int], rates: dict[str, float]) -> tuple[int, list[str]]:
    """
    spent_minor: {"NGN": 13830050, "GBP": 4796, "USD": 5269}  (positive minor units)
    Return (total_in_ngn_minor, currencies_with_no_rate).
    Round each converted amount to a whole number of kobo with round().
    """
    raise NotImplementedError


async def main_async(csv_path: str) -> None:
    """
    1. Load transactions with summariser.load_transactions and get spending per
       currency from summariser.totals_by_currency (the "spent" values).
    2. Fetch the rates you need with fetch_all, using FakeRateAPI(failures={"GBP": 1}).
    3. Print each rate, any errors, and the total spend in NGN using
       summariser.format_money. Also print how long the fetching took
       (time.perf_counter), to see concurrency at work.
    """
    raise NotImplementedError


# ==========================================================================
# Tests: no need to edit below this line
# ==========================================================================

def _run_tests() -> None:
    import time as _t

    def run(coro):
        return asyncio.run(coro)

    def t_fetch_rate():
        return run(fetch_rate(FakeRateAPI(), "GBP")) == 1940.0

    def t_timeout():
        api = FakeRateAPI(slow={"USD": 0.3})
        try:
            run(fetch_rate(api, "USD", timeout=0.05))
        except TimeoutError:
            return True
        return False

    def t_retry_succeeds():
        api = FakeRateAPI(failures={"USD": 2})
        return run(fetch_with_retry(api, "USD")) == 1530.0 and api.calls["USD"] == 3

    def t_retry_gives_up():
        api = FakeRateAPI(failures={"EUR": 10})
        try:
            run(fetch_with_retry(api, "EUR", retries=3))
        except ConnectionError:
            return api.calls["EUR"] == 4
        return False

    def t_no_retry_on_keyerror():
        api = FakeRateAPI()
        try:
            run(fetch_with_retry(api, "XYZ"))
        except KeyError:
            return api.calls["XYZ"] == 1
        return False

    def t_retry_on_timeout():
        # first call is slow (times out), retries are fast
        class SlowFirst(FakeRateAPI):
            async def get_rate(self, currency):
                if self.calls.get(currency, 0) == 0:
                    self.slow = {currency: 0.3}
                else:
                    self.slow = {}
                return await super().get_rate(currency)
        api = SlowFirst(latency=0.01)
        return run(fetch_with_retry(api, "GBP", timeout=0.05)) == 1940.0 and api.calls["GBP"] == 2

    def t_fetch_all_results():
        api = FakeRateAPI(failures={"GBP": 1})
        rates, errors = run(fetch_all(api, ["NGN", "GBP", "USD", "XYZ"]))
        return (rates == {"NGN": 1.0, "GBP": 1940.0, "USD": 1530.0}
                and list(errors) == ["XYZ"] and "KeyError" in errors["XYZ"])

    def t_concurrent():
        api = FakeRateAPI(latency=0.1)
        start = _t.perf_counter()
        run(fetch_all(api, ["NGN", "GBP", "USD", "EUR", "CAD", "GHS"], max_concurrency=6))
        return _t.perf_counter() - start < 0.25  # one-by-one would take 0.6 s

    def t_limited():
        api = FakeRateAPI(latency=0.05)
        run(fetch_all(api, ["NGN", "GBP", "USD", "EUR", "CAD", "GHS"], max_concurrency=2))
        return api.max_in_flight == 2

    def t_convert():
        total, missing = convert_to_ngn({"NGN": 13830050, "GBP": 4796, "USD": 5269, "EUR": 100},
                                        {"NGN": 1.0, "GBP": 1940.0, "USD": 1530.0})
        return total == 13830050 + 9304240 + 8061570 and missing == ["EUR"]

    tests = [
        ("01 fetch_rate returns the rate", t_fetch_rate),
        ("02 fetch_rate times out", t_timeout),
        ("03 retry succeeds after 2 blips", t_retry_succeeds),
        ("04 retry gives up after retries+1 calls", t_retry_gives_up),
        ("05 KeyError is not retried", t_no_retry_on_keyerror),
        ("06 a timeout is retried", t_retry_on_timeout),
        ("07 fetch_all: rates + errors, no crash", t_fetch_all_results),
        ("08 fetch_all runs concurrently", t_concurrent),
        ("09 fetch_all respects max_concurrency", t_limited),
        ("10 convert_to_ngn", t_convert),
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
    print(f"\n{counts['PASS']}/{len(tests)} passing · {counts['FAIL']} failing · {counts['TODO']} to do")
    if counts["PASS"] == len(tests):
        print("All green. Now run:  python async_fetcher.py transactions.csv")


if __name__ == "__main__":
    if "--test" in sys.argv:
        _run_tests()
    else:
        path = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).parent / "transactions.csv")
        asyncio.run(main_async(path))
