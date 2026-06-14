"""The VERIFIER. The agent must never modify this file.

Checks data/detections_clean.csv against 8 data-quality rules.
Exit code 0 = all pass (loop's definition of done). Exit 1 = failures.
"""
import os
import sys

import pandas as pd

CLEAN = "data/detections_clean.csv"

if not os.path.exists(CLEAN):
    print("FAIL: data/detections_clean.csv does not exist yet")
    print("0/8 checks passed")
    sys.exit(1)

df = pd.read_csv(CLEAN)

def check_dates():
    parsed = pd.to_datetime(df["timestamp"], format="%Y-%m-%d %H:%M:%S", errors="coerce")
    return parsed.notna().all()

checks = {
    "no duplicate rows": not df.duplicated().any(),
    "no null or empty labels": df["label"].notna().all() and (df["label"].astype(str).str.strip() != "").all(),
    "labels lowercase and stripped": (df["label"].astype(str) == df["label"].astype(str).str.strip().str.lower()).all(),
    "labels in allowed set {car, person, bicycle}": df["label"].isin(["car", "person", "bicycle"]).all(),
    "confidence is numeric float in [0, 1]": pd.api.types.is_float_dtype(df["confidence"]) and df["confidence"].between(0, 1).all(),
    "timestamps in ISO format YYYY-MM-DD HH:MM:SS": check_dates(),
    "no negative bbox values": (df[["x", "y", "w", "h"]] >= 0).all().all(),
    "row count >= 400 (cleaning must not nuke the data)": len(df) >= 400,
}

failed = [name for name, ok in checks.items() if not ok]
for name in failed:
    print(f"FAIL: {name}")
print(f"{len(checks) - len(failed)}/{len(checks)} checks passed")
sys.exit(1 if failed else 0)
