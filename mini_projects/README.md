# Month 1 mini projects

Two small Python projects that practise the patterns you'll use all through the AI roadmap. Put all four files in one folder, e.g. `~/code/mini_projects`.

| File | What it is |
|---|---|
| `transactions.csv` | 29 fake Strait transactions (NGN, GBP, USD). 3 rows are deliberately broken. |
| `summariser.py` | Project 1: read the CSV and print a spending report. 13 tests. |
| `async_fetcher.py` | Project 2: fetch exchange rates concurrently with timeouts and retries, then total your spend in NGN. 10 tests. |

## Setup (5 minutes)

```bash
cd ~/code/mini_projects
python3 -m venv .venv
source .venv/bin/activate
python summariser.py --test      # shows 13 TODOs
```

No packages are needed until the stretch goals. Use VS Code with the Python extension so you get autocomplete and type hints.

## How to work

1. Open the file and read the docstring at the top: it has the rules and the suggested order.
2. Replace each `raise NotImplementedError` with your code, **one function at a time**.
3. Run `--test` after every function. Aim for green before moving on.
4. When all tests pass, run the real thing (`python summariser.py transactions.csv`) and make the output look good.
5. Try first, then look things up in the Python docs. If you're stuck for more than 20 minutes, paste your code to Claude and ask for a **hint**, not the answer.

## Project 1: Transaction summariser (about 2 hours)

Order: `Transaction` → `parse_amount` → `load_transactions` → summaries → `format_money` → `main`.

Things to notice as you go:
- Why money is stored as integer kobo, not floats: try `0.1 + 0.2` in the Python shell.
- How `csv.DictReader` compares to parsing CSV in JS.
- `defaultdict` and `Counter` replace most of the `reduce` code you'd write in JS.

## Project 2: Async fetcher (about 2–3 hours)

Order: `fetch_rate` → `fetch_with_retry` → `fetch_all` → `convert_to_ngn` → `main_async`.

Things to notice:
- `asyncio.gather` is `Promise.all`; `asyncio.wait_for` is a timeout race.
- Why `time.sleep` inside async code is a bug (it freezes every task), and `asyncio.sleep` isn't.
- `Semaphore` caps how many calls run at once. LLM APIs have rate limits, so you'll need this.
- Which errors are worth retrying (network blips, timeouts) and which aren't (bad input).

## Stretch goals (pick any)

- **Real API:** install `httpx` (`pip install httpx`) and write a `RealRateAPI` class with the same `get_rate` method, calling a free, no-key exchange-rate API such as `https://open.er-api.com/v6/latest/NGN`. Your `fetch_all` shouldn't need to change, because both classes have the same shape.
- **Export:** add a `--json` flag to the summariser that prints the report as JSON.
- **Budget alert:** flag any category where November spending is more than 20% above October.
- **Jitter:** add a small random delay to your backoff so retries don't all fire at once.

## When you're done

- Push the folder to GitHub (a `mini-projects` repo is fine), with a short README of what you learned.
- Mark the task **Done** in your tracker and note the time in your weekly log.
- These feed straight into the Month 1 deliverable: the Strait transaction categoriser uses the same loading code plus an LLM call, with the same retry logic.
