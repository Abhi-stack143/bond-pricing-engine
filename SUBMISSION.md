# Problem 1 – High-Precision Bond Pricing Engine

- **Candidate Name:** Hasic Abhinay Varma
- **Institution:** Vellore Institute of Technology, AP
- **Roll Number:** 23BCE8907
- **GitHub Repository Link:** https://github.com/Abhi-stack143/bond-pricing-engine
- **Target Commit Hash:** <paste commit hash after you push>

## 1. Problem Definition
Price fixed-income instruments deterministically and at high throughput from term sheets and market data, respecting day-count, schedule and calendar conventions, and quantify price sensitivity to yield and to demand.

## 2. Solution Approach with use case
Use case: an Indian debt desk (G-Secs, state development loans, AAA corporate bonds, NCDs).
User flow: (1) load term sheets, holiday calendar, INR zero curve, quotes and the RFQ order book from one JSON file; (2) engine builds schedules; (3) from a clean price it returns yield, accrued, dirty price, durations, convexity, DV01 and z-spread; (4) it reprices each bond under +/-100bp shocks and compares the exact price with the duration+convexity estimate; (5) for bulk repricing on a market tick, the portfolio is compiled once and repriced in one array pass; (6) the order book (price vs quantity in Rs crore) feeds an elasticity estimator that says in plain words whether a price cut raises revenue.
Trade-offs: float64 for speed, validated against a 50-digit Decimal reference rather than Decimal everywhere. Yield maths uses unadjusted scheduled dates (street convention); adjusted dates only drive payment dates.

## 3. User Interface
CLI with a results table, a scenario table and an elasticity summary, plus `outputs/results.json` and `outputs/benchmark.json`. Flags: `--data FILE`, `--csv OUT.csv`, `--no-bench`. No GUI.

## 4. System Architecture & Technical Approach
Street formula: `P_dirty = sum CF_i (1+y/f)^-(w+i)`, w = remaining fraction of the current period, `clean = dirty - accrued`. Conventions: ACT/360, ACT/365F, 30/360 US (Feb-end rules), 30E/360, ACT/ACT ISDA (leap-year split), ACT/ACT ICMA (period-relative); FOLLOWING / MODIFIED_FOLLOWING / PRECEDING; backward schedule generation with EOM and short-stub handling; zero-coupon support.
- **Yield solver:** price is strictly decreasing and convex in y, so the root is unique. Safeguarded Newton keeps a bracket and falls back to bisection, so it cannot diverge. Domain is y >= -50%.
- **Batch engine:** CSR layout (flat flows/times + offsets) and `np.add.reduceat`, giving a fixed summation order and therefore reproducible output.
- **Curve:** log-linear discount-factor interpolation, flat-zero extrapolation; z-spread by bisection.
- **Scenario analysis:** parallel yield shocks, exact repricing vs `dP/P = -D_mod*dy + 0.5*C*dy^2`.
- **Elasticity:** constant-elasticity model ln q = a + e ln p by OLS with t-based 95% CI; flagged elastic only if the CI excludes -1. Revenue impact of a price move follows revenue ~ p^(1+e).

## 5. Invariants, Concurrency & Edge Conditions
Invariants (all covered by the 39 tests): price = par at y = coupon on a coupon date; price strictly decreasing and convex in y; yield<->price round-trip over random bonds; duration/convexity match finite differences; batch equals scalar to 1e-13; identical inputs give identical bytes and results hash; Decimal parity on random bonds; scenario approximation error stays small for small shocks; unit-elastic demand gives zero revenue change.
Edges: settlement on/after maturity or before issue, on a coupon date, zero-coupon, Feb-29/EOM rolls, holiday rolls, short first stub, yields < -50%, non-positive or unattainable prices, no price variation in elasticity data. The engine is pure and immutable, so it is thread-safe without locks.

## 6. Empirical Benchmarks
Environment: Linux sandbox, Python 3.12.3, NumPy 2.5.4, 1 core, single-threaded. 20,000 seeded synthetic bonds (1,534,911 cash flows, mixed conventions), 30 ticks. **Re-run `make run` on your own machine and replace these numbers with yours.**
- Reprice all: p50 13.95 ms, p95 15.85 ms, p99 16.02 ms (~1.43M prices/s)
- Implied yield for all 20,000: 0.55 s, max round-trip error 4.7e-14
- Speedup vs scalar loop: 13.3x
- Compile: 910 us per bond (18.2 s total)
- Sample run: 10 Indian-market bonds, results hash b3d673d58c167cd9, identical across repeated runs
- Elasticity on the sample order book (synthetic, generated with true e = -2.5): estimate -2.58, CI [-2.90, -2.27], flagged elastic
Baseline: synthetic data only.

## 7. Trade-Off Analysis & Scalability Limits
Trade-offs: CSR over a padded matrix (far cheaper on skewed cash-flow counts); float64 over Decimal; Python over a compiled language.
Main bottleneck at scale is schedule compilation (pure-Python date maths, ~0.9 ms per bond here, so about 3 minutes for 200k bonds by extrapolation) and the memory-bound power kernel. Remediation: cache compiled schedules by term-sheet hash; shard across processes (engine is immutable); move compilation and the kernel to Rust/Numba.

## 8. AI Assistance Audit Log
Tool: Claude (Anthropic) via claude.ai for adapting the original engine, adding features and drafting. Code was run and the tests were checked locally.
Issues found and fixed:
1. **Unrealistic demand data**: the first sample order book gave an elasticity of about -38 (quantity fell 2.7x for a 2.7% price move). Diagnosis: made-up numbers, not a code bug. Fix: regenerated the data around e = -2.5.
2. **Test failed on noisy data**: with a narrow price range and noise, the sample order book gave R2 = 0.54 and an unclear CI, so the "elastic" test failed. Fix: widened the price range and reduced noise in the data, not the test.
3. **Test tooling**: pytest was not installed in the build sandbox, so the 39 tests were run with a small stand-in runner. Run `make test` with real pytest before submitting.
