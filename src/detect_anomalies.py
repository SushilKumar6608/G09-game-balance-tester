"""
detect_anomalies.py

Detects balance anomalies in playtesting telemetry.
Works on both the action game and Cities: Skylines datasets.

Method:
- For each mechanic/strategy, compare its primary metric against
  the expected balanced baseline using a statistical test.
- Action game : one-sample proportion z-test against 0.50 win rate
- Cities game : one-sample t-test against the median population
                (median is robust — not pulled up by the outlier)
- If p-value < 0.05, the mechanic is flagged as imbalanced.

Usage:
    python src/detect_anomalies.py action
    python src/detect_anomalies.py cities
"""

import pandas as pd
import numpy as np
from scipy import stats
import sys

# ── Configuration per dataset ─────────────────────────────────────────────────
CONFIGS = {
    "action": {
        "file":      "data/telemetry_action.csv",
        "group_col": "mechanic",
        "metric":    "win",
        "test":      "proportion",
        "baseline":  0.50,        # a fair game = 50% win rate
        "label":     "Action Game",
    },
    "cities": {
        "file":      "data/telemetry_cities.csv",
        "group_col": "strategy",
        "metric":    "final_population",
        "test":      "ttest",
        "baseline":  None,        # computed from data as median session population
        "label":     "Cities: Skylines Style",
    },
}

P_THRESHOLD = 0.05


def test_proportion(group_data, baseline):
    """
    One-sample proportion z-test.
    Tests whether this group's win rate differs from the baseline (0.50).
    """
    wins  = group_data.sum()
    n     = len(group_data)
    p_hat = wins / n

    # Standard error under the null hypothesis (win rate = baseline)
    se = np.sqrt(baseline * (1 - baseline) / n)

    z       = (p_hat - baseline) / se
    p_value = 2 * (1 - stats.norm.cdf(abs(z)))
    return round(z, 3), round(p_value, 4)


def test_ttest(group_data, baseline_sessions):
    """
    Two-sample t-test.
    Tests whether this group's population differs from the baseline sessions.
    baseline_sessions = all individual sessions at or below the median group mean.
    """
    t_stat, p_value = stats.ttest_ind(group_data, baseline_sessions)
    return round(t_stat, 3), round(p_value, 4)


def run_detection(game_type):
    config = CONFIGS[game_type]

    print(f"\n{'='*55}")
    print(f"  Balance Anomaly Detection — {config['label']}")
    print(f"{'='*55}")

    df        = pd.read_csv(config["file"])
    group_col = config["group_col"]
    metric    = config["metric"]
    groups    = sorted(df[group_col].unique())

    print(f"\nLoaded {len(df)} sessions from {config['file']}")

    # For Cities, compute baseline as all sessions belonging to groups
    # whose mean is at or below the median group mean
    # This excludes the outlier from the reference pool
    if config["test"] == "ttest":
        group_means  = df.groupby(group_col)[metric].mean()
        median_mean  = group_means.median()
        baseline_groups   = group_means[group_means <= median_mean].index
        baseline_sessions = df[df[group_col].isin(baseline_groups)][metric]
        baseline_label    = f"median-based baseline ({round(median_mean, 0)})"
    else:
        baseline_sessions = None
        baseline_label    = str(config["baseline"])

    print(f"\nBaseline : {baseline_label}")

    # Show mean per group
    print(f"\nMean {metric} per {group_col}:")
    print(df.groupby(group_col)[metric].mean().round(3).to_string())

    # Test each group against the baseline
    print(f"\n--- Statistical Test Results (p < {P_THRESHOLD} = flagged) ---")
    anomalies = []

    for group in groups:
        group_data   = df[df[group_col] == group][metric]
        group_mean   = group_data.mean()

        if config["test"] == "proportion":
            stat, p_value = test_proportion(group_data, config["baseline"])
            direction     = "OVERPOWERED" if group_mean > config["baseline"] else "UNDERPOWERED"
        else:
            stat, p_value = test_ttest(group_data, baseline_sessions)
            direction     = "OVERPOWERED" if group_mean > baseline_sessions.mean() else "UNDERPOWERED"

        flagged  = p_value < P_THRESHOLD
        flag_str = "⚠  FLAGGED" if flagged else "✓  OK"

        print(f"  {group:<22} stat={stat:>7}  p={p_value:.4f}  {flag_str}")

        if flagged:
            anomalies.append({
                "group":     group,
                "direction": direction,
                "mean":      round(group_mean, 3),
                "p_value":   p_value,
            })

    # Summary
    print(f"\n--- Summary ---")
    if anomalies:
        print(f"⚠  {len(anomalies)} balance issue(s) found:\n")
        for a in anomalies:
            print(f"  [{a['direction']}] {a['group']}")
            print(f"    Mean {metric} : {a['mean']}")
            print(f"    p-value      : {a['p_value']}")
    else:
        print("✓  No balance anomalies detected.")

    return anomalies


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in CONFIGS:
        print("Usage: python src/detect_anomalies.py action")
        print("       python src/detect_anomalies.py cities")
        sys.exit(1)

    run_detection(sys.argv[1])