import json
import os
import sys
from pathlib import Path

def main() -> int:
    model_dir = Path(os.environ.get("MODEL_DIR", "/model"))
    metrics_path = model_dir / "metrics.json"
    threshold = float(os.environ.get("ACCURACY_THRESHOLD", "0.90"))

    if not metrics_path.is_file():
        print(f"ERROR: Metrics file not found at {metrics_path}!")
        return 1

    with metrics_path.open("r", encoding="utf-8") as file:
        metrics = json.load(file)

    accuracy = float(metrics["accuracy"])
    f1_macro = float(metrics["f1_macro"])

    print(f"Model: {metrics["model"]}.")
    print(f"accuracy={accuracy:.4f}; f1_macro={f1_macro:.4f}.")
    print(f"threshold={threshold:.4f}.")

    if accuracy < threshold:
        print("QUALITY GATE FAILED: accuracy is below threshold. Deployment aborted.")
        return 1

    print("QUALITY GATE PASSED: proceeding to deployment.")
    return 0

if __name__ == "__main__":
    sys.exit(main())