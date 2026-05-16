"""
generate_report.py

Reads the telemetry data, runs anomaly detection,
and writes a structured balance report to the reports/ folder.

Usage:
    python src/generate_report.py action
    python src/generate_report.py cities
"""

import pandas as pd
import numpy as np
from scipy import stats
import sys
import os
from datetime import datetime

# ── Reuse the same config and detection logic from detect_anomalies.py ────────
CONFIGS = {
    "action": {
        "file":      "data/telemetry_action.csv",
        "group_col": "mechanic",
        "metric":    "win",
        "test":      "proportion",
        "baseline":  0.50,
        "label":     "Action Game",
    },
    "cities": {
        "file":      "data/telemetry_cities.csv",
        "group_col": "strategy",
        "metric":    "final_population",
        "test":      "ttest",
        "baseline":  None,
        "label":     "Cities: Skylines Style",
    },
}

P_THRESHOLD = 0.05


def test_proportion(group_data, baseline):
    wins    = group_data.sum()
    n       = len(group_data)
    p_hat   = wins / n
    se      = np.sqrt(baseline * (1 - baseline) / n)
    z       = (p_hat - baseline) / se
    p_value = 2 * (1 - stats.norm.cdf(abs(z)))
    return round(z, 3), round(p_value, 4)


def test_ttest(group_data, baseline_sessions):
    t_stat, p_value = stats.ttest_ind(group_data, baseline_sessions)
    return round(t_stat, 3), round(p_value, 4)


def run_detection(df, config):
    group_col = config["group_col"]
    metric    = config["metric"]
    groups    = sorted(df[group_col].unique())

    if config["test"] == "ttest":
        group_means       = df.groupby(group_col)[metric].mean()
        median_mean       = group_means.median()
        baseline_groups   = group_means[group_means <= median_mean].index
        baseline_sessions = df[df[group_col].isin(baseline_groups)][metric]
    else:
        baseline_sessions = None

    results   = []
    anomalies = []

    for group in groups:
        group_data = df[df[group_col] == group][metric]
        group_mean = group_data.mean()

        if config["test"] == "proportion":
            stat, p_value = test_proportion(group_data, config["baseline"])
            direction     = "OVERPOWERED" if group_mean > config["baseline"] else "UNDERPOWERED"
        else:
            stat, p_value = test_ttest(group_data, baseline_sessions)
            direction     = "OVERPOWERED" if group_mean > baseline_sessions.mean() else "UNDERPOWERED"

        flagged = p_value < P_THRESHOLD
        results.append({
            "group":     group,
            "mean":      round(group_mean, 3),
            "stat":      stat,
            "p_value":   p_value,
            "flagged":   flagged,
            "direction": direction if flagged else "OK",
        })
        if flagged:
            anomalies.append(results[-1])

    return results, anomalies


def write_report(game_type):
    config    = CONFIGS[game_type]
    df        = pd.read_csv(config["file"])
    results, anomalies = run_detection(df, config)

    group_col = config["group_col"]
    metric    = config["metric"]
    now       = datetime.now().strftime("%Y-%m-%d %H:%M")

    lines = []
    lines.append("=" * 55)
    lines.append(f"  G09 — Game Balance Report")
    lines.append(f"  {config['label']}")
    lines.append(f"  Generated : {now}")
    lines.append("=" * 55)

    lines.append(f"\nDataset   : {config['file']}")
    lines.append(f"Sessions  : {len(df)}")
    lines.append(f"Metric    : {metric}")
    lines.append(f"Threshold : p < {P_THRESHOLD}")

    lines.append(f"\n--- Mean {metric} per {group_col} ---")
    for r in results:
        lines.append(f"  {r['group']:<22} {r['mean']}")

    lines.append(f"\n--- Statistical Test Results ---")
    for r in results:
        flag = "[FLAGGED]" if r["flagged"] else "[OK]"
        lines.append(
            f"  {r['group']:<22} stat={r['stat']:>7}  p={r['p_value']:.4f}  {flag}"
        )

    lines.append(f"\n--- Summary ---")
    if anomalies:
        lines.append(f"[!] {len(anomalies)} balance issue(s) found:\n")
        for a in anomalies:
            lines.append(f"  [{a['direction']}] {a['group']}")
            lines.append(f"    Mean {metric} : {a['mean']}")
            lines.append(f"    p-value      : {a['p_value']}")
            if a["direction"] == "OVERPOWERED":
                lines.append(f"    Recommendation : Nerf {a['group']} — reduce effectiveness.")
            else:
                lines.append(f"    Recommendation : Buff {a['group']} — increase effectiveness.")
    else:
        lines.append("[OK] No balance anomalies detected.")

    lines.append("\n" + "=" * 55)

    # Write to file
    os.makedirs("reports", exist_ok=True)
    output_path = f"reports/report_{game_type}.txt"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"Report written to {output_path}")
    print("\n".join(lines))


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in CONFIGS:
        print("Usage: python src/generate_report.py action")
        print("       python src/generate_report.py cities")
        sys.exit(1)

    write_report(sys.argv[1])