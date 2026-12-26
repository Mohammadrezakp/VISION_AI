from pathlib import Path
import cv2
import numpy as np


BASE_DIR = Path(__file__).resolve().parents[2]

ROBUSTNESS_DIR = BASE_DIR / "uploads" / "robustness"

ROBUSTNESS_DIR.mkdir(parents=True, exist_ok=True)


def add_gaussian_noise(
    image_path: str,
    mean: float = 0,
    sigma: float = 25
):
    """
    Add Gaussian noise to an image.

    Args:
        image_path: Input image path.
        mean: Mean of Gaussian noise.
        sigma: Standard deviation of Gaussian noise.

    Returns:
        Path of the generated noisy image.
    """

    image = cv2.imread(str(image_path))

    if image is None:
        raise ValueError("Could not read input image.")

    noise = np.random.normal(
        mean,
        sigma,
        image.shape
    )

    noisy_image = image.astype(np.float32) + noise

    noisy_image = np.clip(
        noisy_image,
        0,
        255
    ).astype(np.uint8)

    output_path = ROBUSTNESS_DIR / (
        f"{Path(image_path).stem}_gaussian_noise.jpg"
    )

    success = cv2.imwrite(
        str(output_path),
        noisy_image
    )

    if not success:
        raise RuntimeError("Could not save noisy image.")

    return str(output_path)

def reduce_brightness(
    image_path: str,
    factor: float = 0.5
):
    """
    Reduce image brightness.

    factor:
        1.0 = Original brightness
        0.5 = 50% brightness
        0.2 = 20% brightness
    """

    if not 0 <= factor <= 1:
        raise ValueError("Brightness factor must be between 0 and 1.")

    image = cv2.imread(str(image_path))

    if image is None:
        raise ValueError("Could not read input image.")

    dark_image = (image.astype(np.float32) * factor)
    dark_image = np.clip(dark_image, 0, 255).astype(np.uint8)

    output_path = ROBUSTNESS_DIR / (
        f"{Path(image_path).stem}_low_brightness.jpg"
    )

    success = cv2.imwrite(str(output_path), dark_image)

    if not success:
        raise RuntimeError("Could not save dark image.")

    return str(output_path)
def apply_gaussian_blur(
    image_path: str,
    kernel_size: int = 5
):
    """
    Apply Gaussian Blur to an image.

    kernel_size must be a positive odd number.
    """

    if kernel_size < 3 or kernel_size % 2 == 0:
        raise ValueError(
            "Kernel size must be an odd number greater than or equal to 3."
        )

    image = cv2.imread(str(image_path))

    if image is None:
        raise ValueError("Could not read input image.")

    blurred_image = cv2.GaussianBlur(
        image,
        (kernel_size, kernel_size),
        0
    )

    output_path = ROBUSTNESS_DIR / (
        f"{Path(image_path).stem}_gaussian_blur.jpg"
    )

    success = cv2.imwrite(
        str(output_path),
        blurred_image
    )

    if not success:
        raise RuntimeError("Could not save blurred image.")

    return str(output_path)
from app.services.detection import detect_objects


def run_robustness_experiment(image_path: str):
    """
    Run object detection on original and degraded images
    using both YOLO models.
    """

    experiments = {
        "original": image_path,
        "gaussian_noise": add_gaussian_noise(image_path),
        "low_brightness": reduce_brightness(image_path),
        "gaussian_blur": apply_gaussian_blur(image_path)
    }

    results = {}

    for condition, path in experiments.items():

        results[condition] = {}

        for model_name in ["yolov8n", "yolov8s"]:

            detection = detect_objects(
                image_path=path,
                model_name=model_name
            )

            detections = detection["detections"]

            average_confidence = (
                sum(item["confidence"] for item in detections)
                / len(detections)
                if detections else 0
            )

            results[condition][model_name] = {
                "total_objects": detection["total_objects"],
                "inference_time_ms": detection["inference_time_ms"],
                "average_confidence": round(
                    average_confidence * 100, 2
                )
            }

    return {
        "status": "success",
        "experiments": results
    }
