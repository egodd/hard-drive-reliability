import zipfile
import pandas as pd

MODEL = "ST12000NM0008"
QUARTERS = ["Q3_2025", "Q4_2025", "Q1_2026", "Q2_2026"]
COLS = ["date", "serial_number", "model", "failure",
        "smart_5_raw", "smart_9_raw", "smart_187_raw", "smart_188_raw",
        "smart_194_raw", "smart_197_raw", "smart_198_raw"]

parts = []

for quarter in QUARTERS:
    z = zipfile.ZipFile(f"data/data_{quarter}.zip")
    files = sorted(f for f in z.namelist() if f.endswith(".csv") and "__MACOSX" not in f)

    for f in files:
        day = pd.read_csv(z.open(f), usecols=COLS)
        parts.append(day[day["model"] == MODEL])
    print(quarter, "done")

drives = pd.concat(parts, ignore_index=True)
drives = drives.sort_values(["serial_number", "date"])

drives.to_csv("data/drives.csv", index=False)
print(drives.shape, drives["failure"].sum())