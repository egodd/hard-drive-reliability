import json

import pandas as pd

READING_COLS = ["date", "smart_5_raw", "smart_9_raw", "smart_187_raw",
                "smart_188_raw", "smart_194_raw", "smart_197_raw"]


def last_45_days(drive, end):
    start = end - pd.Timedelta(days=45)
    rows = drive[drive["date"].between(start, end)].sort_values("date")
    rows = rows[READING_COLS].dropna().copy()
    rows["date"] = rows["date"].dt.strftime("%Y-%m-%d")
    return {"serial_number": drive["serial_number"].iloc[0], "readings": rows.to_dict("records")}


drives = pd.read_csv("data/drives.csv", parse_dates=["date"])
examples = {}

failures = drives[(drives["failure"] == 1) & drives["date"].between("2026-04-15", "2026-05-31")]
for row in failures.itertuples():
    drive = drives[drives["serial_number"] == row.serial_number]
    example = last_45_days(drive, row.date - pd.Timedelta(days=3))
    errors = [r["smart_187_raw"] for r in example["readings"]]
    if len(errors) >= 10 and errors[-1] > errors[-8]:
        examples["failed_3_days_later"] = example
        break

failed_serials = set(drives.loc[drives["failure"] == 1, "serial_number"])
may_31 = drives[drives["date"] == "2026-05-31"]
healthy_serial = may_31.loc[~may_31["serial_number"].isin(failed_serials), "serial_number"].iloc[0]
healthy = drives[drives["serial_number"] == healthy_serial]
examples["healthy"] = last_45_days(healthy, pd.Timestamp("2026-05-31"))

with open("examples.json", "w") as f:
    json.dump(examples, f, indent=2)
print("Saved", list(examples))