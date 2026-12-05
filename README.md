# Hexagonal Architecture, the code

The companion repository for the book *Hexagonal Architecture: The Rule, the Pieces, and the
Pressure*. Every listing in the book is extracted from a file here, and every chapter's tests run.

If a listing and the code disagree, the book's build fails. That is the only reason this
repository exists.

## Run it

```bash
docker compose up -d db                 # Postgres on localhost:5432
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest -q tests/ch01
```

Six tests, one database, no network.

## What chapter 1 contains

`examples/ch01/` holds the three files the first chapter quotes:

- `reserve_handler.py`: the endpoint, in two regions (`read` and `write`) because the book shows it
  in two halves. It runs: `python3 examples/ch01/reserve_handler.py` serves on port 8080.
- `release_expired.py`: the job that copies the rule.
- `v0_naive.py`: the first version, which is twelve lines and honest.

The regions are marked in the files:

```python
# region: rule
...
# endregion
```

The book names a region, never a line number, because line numbers rot.

## What chapter 2 contains

`examples/ch02/` is the same rule, with a boundary around it:

- `core/stock.py`: a `Protocol` the core declares for itself, and `can_reserve`, which takes numbers
  and imports nothing outside the language.
- `adapters/postgres_stock.py`: a class that imports the protocol and inherits it, so the arrow
  points from the adapter to the core and the checker reports a mismatch where the class is
  declared.
- `main.py`: the only file that knows both halves exist.

`tests/ch02/test_rule.py` tests the rule with no database. `tests/ch02/test_adapter.py` checks that
the adapter answers the way the core expects, against the real Postgres.

## The job in chapter 1 is wrong on purpose

`release_expired.py` releases an expired hold only when `qty > on_hand - reserved`, which is the
endpoint's question asked in the wrong place. The test in `tests/ch01` asserts what the code
actually does, and its name says so: `test_the_copied_guard_asks_the_wrong_question`.

That is the subject of the chapter. Later chapters replace both the guard and the counter.

## How changes get here

Pull requests only; `main` is protected and requires the **Tests** check to pass. The workflow runs
the chapter tests against Postgres, then `ty` over `examples/` and `tests/`.

```bash
docker compose up -d db
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt ty
.venv/bin/python -m pytest -q && .venv/bin/ty check examples tests
```

## How the book checks this repository

From the manuscript repository:

```bash
./bin/book-verify --code ../hexagonal-book-code
```

For every `<!-- verify: examples/ch01/file.py#region -->` marker it checks the file and region
exist, compares the extracted text with the listing on the page, and runs that chapter's tests.
A drifted listing is a build failure, not a typo.
