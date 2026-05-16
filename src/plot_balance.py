"""
plot_balance.py

Creates a bar chart showing the primary metric per mechanic/strategy.
Flagged mechanics are highlighted in red, balanced ones in steelblue.

Usage:
    python src/plot_balance.py action
    python src/plot_balance.py cities
"""

import pandas as pd
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
import sys
import os

CONFIGS = {
    "action": {
        "file":      "data/telemetry_action.csv",
        "group_col": "mechanic",
        "metric":    "win",
        "test":      "proportion",
        "baseline":  0.50,
        "label":     "Action Game — Win Rate per Mechanic",
        "ylabel":    "Win Rate",
        "baseline_label": "Balanced baseline (0.50)",
    },
    "cities": {
        "file":      "data/telemetry_cities.csv",
        "group_col": "strategy",
        "metric":    "final_population",
        "test":      "ttest",
        "baseline":  None,
        "label":     "Cities: Skylines Style — Avg Population per Strategy",
        "ylabel":    "Mean Final Population",
        "baseline_label": "Median baseline",
    },
}

P_THRESHOLD = 0.05


def test_proportion(group_data, baseline):
    wins    = group_data.sum()
    n       = len(group_data)
    se      = np.sqrt(baseline * (1 - baseline) / n)
    z       = (group_data.mean() - baseline) / se
    p_value = 2 * (1 - stats.norm.cdf(abs(z)))
    return round(p_value, 4)


def test_ttest(group_data, baseline_sessions):
    _, p_value = stats.ttest_ind(group_data, baseline_sessions)
    return round(p_value, 4)


def plot_balance(game_type):
    config    = CONFIGS[game_type]
    df        = pd.read_csv(config["file"])
    group_col = config["group_col"]
    metric    = config["metric"]
    groups    = sorted(df[group_col].unique())

    # Compute baseline for cities
    if config["test"] == "ttest":
        group_means       = df.groupby(group_col)[metric].mean()
        median_mean       = group_means.median()
        baseline_groups   = group_means[group_means <= median_mean].index
        baseline_sessions = df[df[group_col].isin(baseline_groups)][metric]
        baseline_value    = baseline_sessions.mean()
    else:
        baseline_sessions = None
        baseline_value    = config["baseline"]

    # Compute mean and flag status per group
    means   = []
    flagged = []
    for group in groups:
        group_data = df[df[group_col] == group][metric]
        means.append(group_data.mean())

        if config["test"] == "proportion":
            p = test_proportion(group_data, config["baseline"])
        else:
            p = test_ttest(group_data, baseline_sessions)

        flagged.append(p < P_THRESHOLD)

    # Assign bar colours — red if flagged, steelblue if balanced
    colors = ["red" if f else "steelblue" for f in flagged]

    # Draw the chart
    fig, ax = plt.subplots(figsize=(8, 5))

    bars = ax.bar(groups, means, color=colors, edgecolor="white", width=0.6)

    # Baseline reference line
    ax.axhline(
        baseline_value,
        color="gray",
        linestyle="--",
        linewidth=1.2,
        label=config["baseline_label"],
    )

    # Label each bar with its value
    for bar, mean in zip(bars, means):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + (max(means) * 0.01),
            f"{mean:.3f}" if metric == "win" else f"{int(mean):,}",
            ha="center", va="bottom", fontsize=9,
        )

    ax.set_title(config["label"], fontsize=12, fontweight="bold")
    ax.set_xlabel(group_col.capitalize(), fontsize=10)
    ax.set_ylabel(config["ylabel"], fontsize=10)
    ax.legend(fontsize=9)

    # Add a note explaining red bars
    fig.text(
        0.99, 0.01,
        "Red = statistically imbalanced (p < 0.05)",
        ha="right", fontsize=8, color="gray"
    )

    plt.tight_layout()

    os.makedirs("reports", exist_ok=True)
    output_path = f"reports/plot_{game_type}.png"
    plt.savefig(output_path, dpi=150)
    plt.close()
    print(f"Plot saved to {output_path}")


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in CONFIGS:
        print("Usage: python src/plot_balance.py action")
        print("       python src/plot_balance.py cities")
        sys.exit(1)

    plot_balance(sys.argv[1])