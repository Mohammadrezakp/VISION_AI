from pathlib import Path
from functools import lru_cache
import time

from PIL import Image
from ultralytics import YOLO


@lru_cache(maxsize=2)
def load_model(model_name="yolov8n"):

    if model_name not in {"yolov8n", "yolov8s"}:
        raise ValueError("Invalid model name.")

    weights_path = Path("weights") / f"{model_name}.pt"

    if weights_path.exists():
        model_path = str(weights_path)
    else:
        model_path = f"{model_name}.pt"

    print(f"[VISION AI] Loading weights: {model_path}", flush=True)

    return YOLO(model_path)


def detect_objects(image_path: str, model_name="yolov8n"):

    print(f"[VISION AI] Loading model: {model_name}", flush=True)

    model = load_model(model_name)

    print("[VISION AI] Model loaded successfully", flush=True)

    image = Image.open(image_path).convert("RGB")

    print(f"[VISION AI] Image loaded: {image.size}", flush=True)

    start_time = time.perf_counter()

    print("[VISION AI] Starting inference on CPU", flush=True)

    results = model.predict(
        source=image,
        conf=0.25,
        device="cpu",
        verbose=False
    )

    inference_time = (time.perf_counter() - start_time) * 1000

    print(
        f"[VISION AI] Inference completed in {inference_time:.2f} ms",
        flush=True
    )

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

    print(
        f"[VISION AI] Detection completed: {len(detections)} objects",
        flush=True
    )

    return {
        "model": model_name.upper(),
        "total_objects": len(detections),
        "inference_time_ms": round(inference_time, 2),
        "detections": detections
    }
