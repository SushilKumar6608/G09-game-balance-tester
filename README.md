# G09 — AI Game Balance Tester

Automated playtesting analysis tool that detects statistically imbalanced
game mechanics from session telemetry data.

---

## What it does

Ingests playtesting session data, runs statistical tests on each mechanic
or strategy, and produces a balance report identifying which mechanics are
overpowered or underpowered — and recommending fixes.

---

## Why this matters

Manual playtesting is slow and inconsistent. This tool automates the
detection step: given hundreds of sessions, it finds balance issues in
seconds and produces a structured report a QA team can act on directly.

---

## Two game domains

The same pipeline runs on two different game types, showing the approach
generalises across genres:

| Domain | Overpowered mechanic | Signal used |
|---|---|---|
| Action game (Sword / Bow / Magic / Shield / Bomb) | Bomb | Win rate |
| City builder (Cities: Skylines style) | Public Transport strategy | Final population |

Playtesting telemetry is synthetic — real studio data is proprietary.
The synthetic data is designed to reflect realistic session distributions
(win rates, session lengths, city growth patterns) with one mechanic
intentionally injected as overpowered so the detector has a real signal
to find.

---

## Detection method

For each mechanic or strategy, we test whether its primary metric differs
significantly from the expected balanced baseline:

- **Action game** — one-sample proportion z-test against 0.50 win rate
- **City builder** — two-sample t-test against a median-based baseline

If p-value < 0.05, the mechanic is flagged as imbalanced.

This is the same statistical reasoning used in A/B testing and QA
anomaly detection pipelines.

---

## Project structure

```
g09-game-balance-tester/
├── src/
│   ├── generate_telemetry_action.py   # synthetic action game sessions
│   ├── generate_telemetry_cities.py   # synthetic city builder sessions
│   ├── detect_anomalies.py            # statistical detection, both datasets
│   ├── generate_report.py             # writes balance report to reports/
│   └── plot_balance.py                # bar chart, flagged mechanics in red
├── data/
│   ├── telemetry_action.csv
│   └── telemetry_cities.csv
├── reports/
│   ├── report_action.txt
│   ├── report_cities.txt
│   ├── plot_action.png
│   └── plot_cities.png
├── run_all.py                         # runs full pipeline end to end
└── README.md
```

---

## How to run

```bash
# Set up environment
conda create --prefix D:\conda-envs\g09-game-balance python=3.11 -y
conda activate D:\conda-envs\g09-game-balance
pip install pandas numpy scipy matplotlib seaborn --no-cache-dir

# Run full pipeline (generates data, detects anomalies, writes reports and plots)
python run_all.py

# Or run individual steps
python src/detect_anomalies.py action
python src/detect_anomalies.py cities
python src/generate_report.py action
python src/generate_report.py cities
python src/plot_balance.py action
python src/plot_balance.py cities
```

---

## Results

**Action game** — Bomb flagged as OVERPOWERED (win rate 0.867 vs baseline
0.50, p < 0.0001). All other mechanics within normal range.

**City builder** — Public Transport flagged as OVERPOWERED (mean population
71,040 vs baseline ~50,000, p < 0.0001). All other strategies within
normal range.

---

## Stack

Python 3.11 · pandas · numpy · scipy · matplotlib · seaborn
