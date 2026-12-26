from pathlib import Path
from ultralytics import YOLO
from PIL import Image
import time

BASE_DIR = Path(__file__).resolve().parents[2]

WEIGHTS_DIR = BASE_DIR / "weights"

# Available AI models
MODELS = {
    "yolov8n": None,
    "yolov8s": None
}


def load_model(model_name: str):

    if model_name not in MODELS:
        raise ValueError(f"Unknown model: {model_name}")

    if MODELS[model_name] is None:

        model_path = WEIGHTS_DIR / f"{model_name}.pt"

        MODELS[model_name] = YOLO(str(model_path))

    return MODELS[model_name]


def detect_objects(image_path: str, model_name="yolov8n"):

    model = load_model(model_name)

    image = Image.open(image_path).convert("RGB")

    start_time = time.perf_counter()

    results = model.predict(
        source=image,
        conf=0.25,
        device="cpu",
        verbose=False
    )

    inference_time = (time.perf_counter() - start_time) * 1000

    detections = []

    for result in results:

        for box in result.boxes:

            class_id = int(box.cls[0])
            confidence = float(box.conf[0])
            coordinates = box.xyxy[0].tolist()

            detections.append({
                "class_id": class_id,
                "class_name": model.names[class_id],
                "confidence": round(confidence, 4),
                "box": [
                    round(value, 2)
                    for value in coordinates
                ]
            })

    image.close()

    return {
        "model": model_name.upper(),
        "total_objects": len(detections),
        "inference_time_ms": round(inference_time, 2),
        "detections": detections
    }
