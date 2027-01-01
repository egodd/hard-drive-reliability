import pickle

import pandas as pd
import xgboost as xgb
from sklearn.metrics import average_precision_score

from features import FEATURE_COLS, add_features

THRESHOLD = 0.1108


def add_labels(drives):
    failed = drives[drives["failure"] == 1]
    fail_dates = failed.groupby("serial_number")["date"].min()
    fail_date = drives["serial_number"].map(fail_dates)
    days_to_fail = (fail_date - drives["date"]).dt.days
    drives["y"] = days_to_fail.between(1, 30).astype(int)

    last_day = drives["date"].max()
    cutoff = last_day - pd.Timedelta(days=30)
    last_seen = drives.groupby("serial_number")["date"].transform("max")
    vanished = fail_date.isna() & (last_seen < last_day)
    unknown = vanished & ((last_seen - drives["date"]).dt.days < 30)
    after_failure = days_to_fail <= 0
    return drives[(drives["date"] <= cutoff) & ~unknown & ~after_failure]


print("Loading data")
drives = pd.read_csv("data/drives.csv", parse_dates=["date"])

print("Building labels and features")
data = add_features(add_labels(drives))
train = data[data["date"] <= "2025-12-31"]
val = data[data["date"].between("2026-02-01", "2026-02-28")]

print("Training")
model = xgb.XGBClassifier(
    n_estimators=65, learning_rate=0.03, max_depth=4, min_child_weight=10,
    subsample=0.7, colsample_bytree=0.8, scale_pos_weight=1,
    eval_metric="aucpr", random_state=42, n_jobs=-1)
model.fit(train[FEATURE_COLS], train["y"])

scores = model.predict_proba(val[FEATURE_COLS])[:, 1]
print("Validation PR-AUC:", round(average_precision_score(val["y"], scores), 4))

with open("model.bin", "wb") as f:
    pickle.dump({"model": model, "features": FEATURE_COLS, "threshold": THRESHOLD}, f)
print("Saved model.bin")