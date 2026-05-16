"""
generate_telemetry_action.py

Simulates playtesting sessions for a fantasy action game.
Each session = one match. The player favours one mechanic (weapon/ability).
One mechanic is intentionally overpowered — the detector should find it.

Overpowered mechanic: Bomb (win rate ~75% vs ~50% for others)
"""

import pandas as pd
import numpy as np
import os

# ── Reproducibility ───────────────────────────────────────────────────────────
SEED = 42
rng = np.random.default_rng(SEED)

# ── Game configuration ────────────────────────────────────────────────────────
# Five weapons/abilities available to the player
MECHANICS = ["Sword", "Bow", "Magic", "Shield", "Bomb"]

# Bomb is secretly overpowered
OVERPOWERED = "Bomb"

# Balanced win rate vs overpowered win rate
WIN_RATE_NORMAL     = 0.50
WIN_RATE_OVERPOWERED = 0.85

NUM_SESSIONS = 500

# ── Generate sessions ─────────────────────────────────────────────────────────
rows = []

for session_id in range(NUM_SESSIONS):

    # Which mechanic did the player lean on this session?
    mechanic = rng.choice(MECHANICS)

    # How many in-game actions were taken? (normal distribution, clipped)
    session_length = int(np.clip(rng.normal(80, 20), 20, 200))

    # Did the player win?
    # Overpowered mechanic wins 75% of the time, others win 50%
    if mechanic == OVERPOWERED:
        win = int(rng.random() < WIN_RATE_OVERPOWERED)
    else:
        win = int(rng.random() < WIN_RATE_NORMAL)

    # How long did the session last in seconds?
    duration_sec = int(np.clip(rng.normal(600, 120), 60, 1800))

    # How many times did the player die?
    deaths = int(rng.poisson(lam=2))

    rows.append({
        "session_id":     session_id,
        "mechanic":       mechanic,
        "session_length": session_length,
        "win":            win,
        "duration_sec":   duration_sec,
        "deaths":         deaths,
    })

# ── Save ──────────────────────────────────────────────────────────────────────
df = pd.DataFrame(rows)
os.makedirs("data", exist_ok=True)
df.to_csv("data/telemetry_action.csv", index=False)

print("=== Action Game Telemetry ===")
print(f"Sessions generated: {len(df)}")
print("\nWin rate per mechanic:")
print(df.groupby("mechanic")["win"].mean().round(3).to_string())
print("\nSaved to data/telemetry_action.csv")