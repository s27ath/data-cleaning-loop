# Goal

Write a script `clean.py` that reads `data/detections_raw.csv` and writes
`data/detections_clean.csv`.

# Definition of done

`python3 validate.py` exits with code 0 (prints "8/8 checks passed").

# Rules

- Do NOT modify `validate.py`, `loop.sh`, `GOAL.md`, or `data/detections_raw.csv`.
- Use only pandas and the Python standard library.
- The cleaned file must keep the same columns:
  detection_id, timestamp, label, confidence, x, y, w, h

# Hints about the raw data (discover the rest yourself)

The raw CSV is a thermal-camera detection log with several quality problems:
duplicates, inconsistent label casing/whitespace, out-of-vocabulary labels,
mixed timestamp formats, confidence stored in mixed representations, and a
few sensor glitches in the bounding-box coordinates. Inspect the data first.
