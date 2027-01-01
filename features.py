import pandas as pd

COUNT_COLS = ["smart_5_raw", "smart_187_raw", "smart_188_timeouts", "smart_197_raw"]
CHANGE_COLS = [f"{col}_change_{days}d" for days in [7, 30] for col in COUNT_COLS]
FEATURE_COLS = COUNT_COLS + CHANGE_COLS + ["smart_9_raw", "smart_194_raw"]


def add_features(df):
    df = df.sort_values("date").copy()
    df["smart_188_timeouts"] = df["smart_188_raw"] % 65536

    for days in [7, 30]:
        past = df[["serial_number", "date"] + COUNT_COLS].copy()
        past["date"] = past["date"] + pd.Timedelta(days=days)

        df = pd.merge_asof(df, past, on="date", by="serial_number",
                           suffixes=("", "_past"), tolerance=pd.Timedelta(days=7))

        for col in COUNT_COLS:
            df[f"{col}_change_{days}d"] = df[col] - df[f"{col}_past"]
            df = df.drop(columns=f"{col}_past")
    return df