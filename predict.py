import pickle
from datetime import date

import pandas as pd
import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field

from features import add_features

with open("model.bin", "rb") as f:
    saved = pickle.load(f)

app = FastAPI(title="hard-drive-failure-prediction")


class Reading(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date: date
    smart_5_raw: float = Field(ge=0)
    smart_9_raw: float = Field(ge=0)
    smart_187_raw: float = Field(ge=0)
    smart_188_raw: float = Field(ge=0)
    smart_194_raw: float
    smart_197_raw: float = Field(ge=0)


class DriveHistory(BaseModel):
    model_config = ConfigDict(extra="forbid")

    serial_number: str
    readings: list[Reading] = Field(min_length=1)


class Prediction(BaseModel):
    serial_number: str
    scored_date: date
    failure_risk: float
    check_drive: bool


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(drive: DriveHistory) -> Prediction:
    df = pd.DataFrame([r.model_dump() for r in drive.readings])
    df["date"] = pd.to_datetime(df["date"]).astype("datetime64[us]")
    df["serial_number"] = drive.serial_number

    latest = add_features(df).tail(1)
    risk = float(saved["model"].predict_proba(latest[saved["features"]])[0, 1])

    return Prediction(
        serial_number=drive.serial_number,
        scored_date=latest["date"].iloc[0].date(),
        failure_risk=round(risk, 4),
        check_drive=risk >= saved["threshold"],
    )


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=9696)