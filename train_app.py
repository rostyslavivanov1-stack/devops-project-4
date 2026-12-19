import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import joblib
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split

MODEL_DIR: Path = Path(os.getenv("MODEL_DIR", "/model"))
MODEL_PATH: Path = MODEL_DIR / "model.joblib"
METRICS_PATH: Path = MODEL_DIR / "metrics.json"

def train() -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    X, y = load_iris(return_X_y=True)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=8, stratify=y)

    model = LogisticRegression(max_iter=200)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    metrics: dict[str, Any] = {
        "model": "LogisticRegression",
        "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
        "f1_macro": round(float(f1_score(y_test, y_pred, average="macro")), 4),
        "n_train": int(len(X_train)),
        "n_test": int(len(X_test)),
        "trained_at": datetime.now(timezone.utc).isoformat(),
    }

    joblib.dump(model, MODEL_PATH)
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(f"Saved model to {MODEL_PATH}")
    print(f"Saved metrics to {METRICS_PATH}: {metrics}")

if __name__ == "__main__":
    train()