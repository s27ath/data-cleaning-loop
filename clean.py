import pandas as pd

df = pd.read_csv("data/detections_raw.csv")

# Drop exact duplicates
df = df.drop_duplicates()

# Normalize timestamps — handle three formats
def parse_timestamp(ts):
    for fmt in ("%Y-%m-%d %H:%M:%S", "%m/%d/%Y %H:%M", "%d-%b-%Y %H:%M:%S"):
        try:
            return pd.to_datetime(ts, format=fmt)
        except (ValueError, TypeError):
            pass
    return pd.NaT

df["timestamp"] = df["timestamp"].apply(parse_timestamp).dt.strftime("%Y-%m-%d %H:%M:%S")

# Normalize labels: strip whitespace and lowercase
df["label"] = df["label"].astype(str).str.strip().str.lower()

# Drop rows with null/empty labels or out-of-vocabulary labels
allowed = {"car", "person", "bicycle"}
df = df[df["label"].isin(allowed)]

# Normalize confidence: strip whitespace, convert "xx%" to float
def parse_confidence(v):
    v = str(v).strip()
    if v.endswith("%"):
        return float(v[:-1]) / 100.0
    return float(v)

df["confidence"] = df["confidence"].apply(parse_confidence)

# Fix sensor glitches: negative bbox values → absolute value
for col in ["x", "y", "w", "h"]:
    df[col] = df[col].abs()

df.to_csv("data/detections_clean.csv", index=False)
