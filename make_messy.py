"""Generates data/detections_raw.csv with 6 deliberate quality problems.
Run once: python3 make_messy.py  (already run for you — raw CSV is included)
"""
import random
import pandas as pd
from datetime import datetime, timedelta

random.seed(42)

LABELS_CLEAN = ["car", "person", "bicycle"]
rows = []
start = datetime(2026, 5, 1, 6, 0, 0)

def messy_label(lab):
    style = random.random()
    if style < 0.30:
        return lab.capitalize()          # "Car"
    if style < 0.45:
        return lab.upper()               # "PERSON"
    if style < 0.65:
        return f"  {lab} "               # whitespace junk
    return lab

def messy_conf(c):
    style = random.random()
    if style < 0.35:
        return f"{int(round(c * 100))}%"   # "91%"
    if style < 0.55:
        return f" {c:.2f} "                # " 0.87 "
    return f"{c:.2f}"

def messy_ts(ts):
    style = random.random()
    if style < 0.50:
        return ts.strftime("%Y-%m-%d %H:%M:%S")     # ISO (already clean)
    if style < 0.80:
        return ts.strftime("%m/%d/%Y %H:%M")        # US, no seconds
    return ts.strftime("%d-%b-%Y %H:%M:%S")         # 01-May-2026

for i in range(455):
    ts = start + timedelta(seconds=random.randint(0, 60 * 60 * 24 * 30))
    lab = random.choice(LABELS_CLEAN)
    conf = round(random.uniform(0.40, 0.99), 2)
    x, y = random.randint(0, 600), random.randint(0, 460)
    w, h = random.randint(12, 120), random.randint(12, 120)
    rows.append({
        "detection_id": f"D{i:05d}",
        "timestamp": messy_ts(ts),
        "label": messy_label(lab),
        "confidence": messy_conf(conf),
        "x": x, "y": y, "w": w, "h": h,
    })

# Problem: ~15 rows with missing labels
for r in random.sample(rows, 15):
    r["label"] = ""

# Problem: ~18 rows with an out-of-vocabulary label
for r in random.sample(rows, 18):
    if r["label"].strip():
        r["label"] = random.choice(["truck", "Truck", "dog", "unknown"])

# Problem: ~10 rows with negative bbox coords (sensor glitch)
for r in random.sample(rows, 10):
    r["x"] = -abs(r["x"]) - 1

# Problem: ~30 exact duplicate rows
rows += [dict(r) for r in random.sample(rows, 30)]

random.shuffle(rows)
pd.DataFrame(rows).to_csv("data/detections_raw.csv", index=False)
print(f"wrote {len(rows)} rows")
