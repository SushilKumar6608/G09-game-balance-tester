"""
run_all.py

Runs the full G09 pipeline end to end.
    1. Generate telemetry for both game types
    2. Run anomaly detection and print results
    3. Write balance reports to reports/
    4. Save balance plots to reports/

Usage:
    python run_all.py
"""

import subprocess
import sys

python = sys.executable

steps = [
    ("Generating action game telemetry...",      ["python", "src/generate_telemetry_action.py"]),
    ("Generating Cities: Skylines telemetry...", ["python", "src/generate_telemetry_cities.py"]),
    ("Running anomaly detection — action...",    ["python", "src/detect_anomalies.py", "action"]),
    ("Running anomaly detection — cities...",    ["python", "src/detect_anomalies.py", "cities"]),
    ("Writing reports...",                       ["python", "src/generate_report.py", "action"]),
    ("Writing reports...",                       ["python", "src/generate_report.py", "cities"]),
    ("Saving plots...",                          ["python", "src/plot_balance.py", "action"]),
    ("Saving plots...",                          ["python", "src/plot_balance.py", "cities"]),
]

for label, cmd in steps:
    print(f"\n{'─'*45}")
    print(f"  {label}")
    print(f"{'─'*45}")
    result = subprocess.run(cmd)
    if result.returncode != 0:
        print(f"ERROR: step failed — {cmd}")
        sys.exit(1)

print("\n" + "="*45)
print("  Pipeline complete.")
print("  Reports : reports/report_action.txt")
print("            reports/report_cities.txt")
print("  Plots   : reports/plot_action.png")
print("            reports/plot_cities.png")
print("="*45)