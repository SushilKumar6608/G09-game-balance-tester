"""
generate_telemetry_cities.py

Simulates playtesting sessions for a Cities: Skylines style city-builder.
Each session = one full city-building run by a QA tester.
The player commits to a primary strategy for growing their city.

Overpowered strategy: Public_Transport
- Leads to ~30% higher final population than other strategies
- QA question: is this strategy so strong it makes others non-viable?
"""

import pandas as pd
import numpy as np
import os

# ── Reproducibility ───────────────────────────────────────────────────────────
SEED = 42
rng = np.random.default_rng(SEED)

# ── Game configuration ────────────────────────────────────────────────────────
# Five city-building strategies a player can focus on
STRATEGIES = [
    "Public_Transport",   # overpowered — too strong
    "Industry_Heavy",     # balanced
    "Green_City",         # balanced
    "Tourism_Focus",      # balanced
    "Residential_Sprawl", # balanced
]

OVERPOWERED = "Public_Transport"

NUM_SESSIONS = 500

# ── Generate sessions ─────────────────────────────────────────────────────────
rows = []

for session_id in range(NUM_SESSIONS):

    # Which strategy did the QA tester use this run?
    strategy = rng.choice(STRATEGIES)

    # Final population reached (main success metric in Cities: Skylines)
    # Public Transport cities grow ~30% larger on average
    if strategy == OVERPOWERED:
        final_population = int(np.clip(rng.normal(72000, 12000), 10000, 120000))
    else:
        final_population = int(np.clip(rng.normal(50000, 12000), 10000, 120000))

    # Citizen happiness score at session end (0–100)
    # Public Transport also produces slightly higher happiness
    if strategy == OVERPOWERED:
        happiness_score = round(np.clip(rng.normal(78, 8), 30, 100), 1)
    else:
        happiness_score = round(np.clip(rng.normal(70, 10), 30, 100), 1)

    # Was the city budget in surplus at session end?
    # Public Transport cities are more profitable
    if strategy == OVERPOWERED:
        budget_surplus = int(rng.random() < 0.72)
    else:
        budget_surplus = int(rng.random() < 0.50)

    # How many hours of in-game time the session lasted
    session_hours = round(np.clip(rng.normal(6.0, 1.5), 1.0, 12.0), 1)

    # How many progression milestones the city reached
    milestones_reached = int(np.clip(rng.normal(7, 2), 1, 15))

    # How many times did the city nearly go bankrupt?
    bankruptcy_events = int(rng.poisson(lam=1))

    rows.append({
        "session_id":        session_id,
        "strategy":          strategy,
        "final_population":  final_population,
        "happiness_score":   happiness_score,
        "budget_surplus":    budget_surplus,
        "session_hours":     session_hours,
        "milestones_reached": milestones_reached,
        "bankruptcy_events": bankruptcy_events,
    })

# ── Save ──────────────────────────────────────────────────────────────────────
df = pd.DataFrame(rows)
os.makedirs("data", exist_ok=True)
df.to_csv("data/telemetry_cities.csv", index=False)

print("=== Cities: Skylines Style Telemetry ===")
print(f"Sessions generated: {len(df)}")
print("\nAverage final population per strategy:")
print(df.groupby("strategy")["final_population"].mean().round(0).to_string())
print("\nBudget surplus rate per strategy:")
print(df.groupby("strategy")["budget_surplus"].mean().round(3).to_string())
print("\nSaved to data/telemetry_cities.csv")