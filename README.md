# bondpricer – High-Precision Bond Pricing Engine

Deterministic, high-throughput bond pricing: term-sheet conventions, day-counts, business-day
calendars, cash-flow schedules (stubs / EOM), price<->yield, duration / convexity / DV01,
zero-curve pricing + z-spread, price elasticity of demand, and a vectorised batch engine.

## What is different from the original challenge project
- Package renamed `bondpricer`; Indian-market sample data (G-Secs, SDL, AAA corporate, NCDs, zero, long infra bond) with Indian holidays and an INR zero curve.
- New: parallel-shock scenario analysis (exact repricing vs duration+convexity approximation).
- New: revenue-impact helper and plain-language pricing advice from the elasticity confidence interval.
- New: order book (price vs quantity in Rs crore) lives in the data file instead of being synthetic.
- New: CLI flags `--data FILE`, `--csv OUT.csv`, `--no-bench`.

## Run
```
make run-local                                   # needs: pip install -r requirements.txt
PYTHONPATH=src python -m bondpricer --no-bench --csv table.csv
make test                                        # 39 tests
make run                                         # same, in Docker
```
Outputs: console tables + `outputs/results.json` (with SHA-256 => proves determinism) + `outputs/benchmark.json`.
`BENCH_N=100000` runs a bigger benchmark.

## Flow
```
term sheet (Bond) --schedule()--> Periods (accrual dates, adjusted pay dates, coupons)
   --compile_bond(settle)--> CompiledBond (times in periods, flows, accrued)
   --> price_from_yield / yield_from_price / analytics / scenario_table      [scalar, exact]
   --> BondBatch (CSR arrays) --> dirty / implied_yield / modified_duration   [vectorised]
market data: ZeroCurve (log-linear DF) --> price_from_curve / z_spread
order flow:  fit_elasticity (log-log OLS + 95% CI) --> pricing_advice / revenue_change_pct
```
Layout: `src/bondpricer/{daycount,calendar_utils,bond,pricing,batch,curve,demand}.py`, `tests/`, `data/`.
