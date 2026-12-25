# CoW Protocol Settlement Analytics

A Python + SQL data pipeline that pulls CoW Protocol settlements straight from Ethereum mainnet, stores them in DuckDB, validates the data automatically, and analyses solver competition.

![CoW Protocol settlements per hour](output/settlements_per_hour.png)

## What it does

1. **Fetch:** reads `Settlement`, `Trade` and `Interaction` events from the GPv2Settlement contract ([`0x9008D19f58AAbD9eD0D60971565AA8510560ab41`](https://etherscan.io/address/0x9008D19f58AAbD9eD0D60971565AA8510560ab41)) through an Ethereum RPC. Logs are requested in 10-block chunks (the free-tier limit), and the fetcher shrinks the chunk and retries when the RPC rejects a range or rate-limits (HTTP 429).
2. **Decode:** turns raw logs into readable rows with `eth_abi`: solver, owner, sell/buy tokens, amounts, order UID, interaction target and selector.
3. **Load:** saves to DuckDB in 500-block windows.
   - Every event is keyed by `(tx_hash, log_index)` and inserted with `INSERT OR IGNORE`, so re-running over the same blocks never creates duplicates.
   - Each window is saved in a single transaction (`BEGIN` / `COMMIT` / `ROLLBACK`), so a crash never leaves a half-saved window.
   - `uint256` amounts are stored exactly as text, with a float copy for analysis.
4. **Validate:** `quality_checks.py` runs automated checks:
   - every trade belongs to a settlement transaction
   - settlements with zero trades are flagged
   - no transaction has more than one `Settlement` event
   - no trade is missing a timestamp
   - no hour inside the loaded range is missing (gap detection)
5. **Analyse:** SQL in `sql/`, charts in `output/`.

## Data

Ethereum mainnet, **2026-12-23 14:04 UTC to 2026-12-25 09:00 UTC** (~43 hours):

| Table | Rows |
| --- | --- |
| settlements | 17,452 |
| trades | 18,849 |
| interactions | 54,057 |

## Key findings

Full details and evidence are in [FINDINGS.md](FINDINGS.md).


- **Maintenance batches:** a few settlements contain zero trades. I traced them to a module-controlled Safe (`0x423c…7935`) that runs every ~1,787 blocks (~6 hours). Every one pre-signs sell orders owned by the settlement contract; some also transfer WETH out of it. They are not user trades, so they are excluded from solver statistics.
- **Multiple settlements per block:** blocks that contain a settlement have ~1.85 settlements on average. This is consistent with combinatorial auctions, where one auction can have several winning solvers.
- **About one trade per batch:** top solvers average 1.00–1.17 trades per settlement.
- **Solver concentration:** one solver (`0x4940…1862`) won 24.5% of user batches; the top two won 38.0%.
- **External liquidity:** 99.7% of user batches (all but 44 of 17,445) … ~3.09 external calls per batch.
- **`fee_amount` is always 0:** across all trades in the sample, the Trade event's `fee_amount` field is 0. Fees are reflected in execution prices instead.

## How a data-quality check caught real problems

**Zero-trade settlements.** The check "settlements with zero trades" first returned 4 (and 7 after loading ~43 hours, matching one every ~6 hours). My first hypothesis was a partial load from a run I had interrupted, but the block numbers did not match that run, so I ruled it out. The evidence (one non-solver address, a regular ~6-hour interval, and the transaction logs on Etherscan) showed they were protocol maintenance batches. Dune's CoW Protocol model excludes them the same way (`num_trades > 0`).

**A 15-hour gap.** The hourly chart showed a long stretch with no settlements. CoW is never silent for an hour on Ethereum, so this had to be missing data: the pipeline simply had not been run for those blocks. I backfilled them (safe, because loads ignore duplicates) and added an automatic gap check, so a gap like this now fails the quality checks instead of silently skewing every "last 24 hours" number.

## Project structure

```
pipeline/
  fetch.py        # chunked log fetching, retries, batched block timestamps
  decode.py       # raw logs -> Python dicts
  db.py           # DuckDB schema, idempotent and atomic loading
sql/
  01_solver_leaderboard.sql
  02_amm_usage.sql
tests/
  test_decode.py  # unit test for Trade event decoding
run_pipeline.py   # fetch -> decode -> load, in 500-block windows
quality_checks.py # automated data validation
run_sql.py        # run any .sql file against the database
charts.py         # charts saved to output/
FINDINGS.md       # investigations and evidence
scripts/          # one-off checks and investigation scripts
```

## Run it

Requires Python 3.10+ and an Ethereum mainnet RPC URL (a free Alchemy key works).

```bash
python -m venv venv
venv\Scripts\activate            # Windows (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt

# create a .env file containing:
# ETH_RPC_URL=https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY

python run_pipeline.py 7200      # load the last ~7,200 blocks (~24 hours)
python quality_checks.py         # validate the data
python run_sql.py sql/01_solver_leaderboard.sql
python run_sql.py sql/02_amm_usage.sql
python charts.py                 # writes output/settlements_per_hour.png
python -m pytest -v              # run the tests
```

## Limitations and next steps

- **No USD prices yet:** volumes are in raw token units. Next step: join a price source to compute USD volume and trader surplus.
- **Solver names:** public solver lists name only a few of the active addresses, so most solvers are shown by address.
- **External calls are an upper bound on AMM usage:** they also include non-swap calls such as WETH unwraps and approvals. Classifying calls by selector would separate swaps from other calls.
- **More tests:** the decoder has a unit test; the loader and SQL analyses could have tests on a small fixture database.
