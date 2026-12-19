from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
from pathlib import Path
import joblib
import json
from typing import Any

MODEL_DIR: Path = Path(os.getenv("MODEL_DIR", "/model"))
MODEL_PATH: Path = MODEL_DIR / "model.joblib"
METRICS_PATH: Path = MODEL_DIR / "metrics.json"
CLASSES: list[str] = ["setosa", "versicolor", "virginica"]

app = FastAPI(title="Iris ML API")

class IrisFeatures(BaseModel):
    sepal_length: float
    sepal_width: float
    petal_length: float
    petal_width: float

@app.get("/health")
def health() -> dict[str, str | bool]:
    return {"status": "ok", "model_loaded": MODEL_PATH.exists()}

@app.get("/metrics")
def get_metrics() -> dict[str, Any]:
    if not METRICS_PATH.exists():
        raise HTTPException(status_code=404, detail="metrics.json not found")
    return json.loads(METRICS_PATH.read_text())

@app.post("/predict")
def predict(features: IrisFeatures) -> dict[str, int | str]:
    if not MODEL_PATH.exists():
        raise HTTPException(status_code=503, detail="Model not trained yet")

    model = joblib.load(MODEL_PATH)
    sample: list[list[float]] = [[features.sepal_length, features.sepal_width, features.petal_length, features.petal_width]]
    pred_idx = int(model.predict(sample)[0])
    return {"class_id": pred_idx, "class_name": CLASSES[pred_idx]}