from pathlib import Path
from uuid import uuid4
from io import BytesIO

from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from PIL import Image, UnidentifiedImageError

from app.services.detection import detect_objects
from app.services.robustness import run_robustness_experiment
router = APIRouter(prefix="/api/detection", tags=["Object Detection"])

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_UPLOAD_SIZE_BYTES = 10 * 1024 * 1024
ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG"}

AVAILABLE_MODELS = {"yolov8n", "yolov8s"}


def _validate_image_upload(content: bytes) -> str:
    """Validate uploaded image bytes by content (not MIME type alone)."""
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    if len(content) > MAX_UPLOAD_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail="Image is too large. Maximum allowed size is 10 MB.",
        )

    try:
        with Image.open(BytesIO(content)) as image:
            image_format = (image.format or "").upper()
            image.verify()
    except (UnidentifiedImageError, OSError):
        raise HTTPException(
            status_code=400,
            detail="Invalid image file. Please upload a valid JPG or PNG image.",
        )

    if image_format not in ALLOWED_IMAGE_FORMATS:
        raise HTTPException(
            status_code=400,
            detail="Only JPG and PNG images are supported.",
        )

    return image_format


@router.post("/analyze")
async def analyze_image(
    file: UploadFile = File(...),
    model_name: str = Form("yolov8n")
):
    print("[VISION AI API] Analyze request received", flush=True)
    if model_name not in AVAILABLE_MODELS:
        raise HTTPException(
            status_code=400,
            detail="Invalid model selection."
        )

    image_path = None

    try:
        content = await file.read()
        image_format = _validate_image_upload(content)
        extension = ".jpg" if image_format == "JPEG" else ".png"
        image_path = UPLOAD_DIR / f"{uuid4().hex}{extension}"

        image_path.write_bytes(content)

        result = detect_objects(
            str(image_path),
            model_name=model_name
        )

        return {
            "status": "success",
            "filename": file.filename,
            "result": result
        }

    except HTTPException:
        raise

    except (UnidentifiedImageError, OSError):
        raise HTTPException(
            status_code=400,
            detail="Invalid image file. Please upload a valid JPG or PNG image."
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        print(f"[VISION AI API] Analyze error: {error}", flush=True)
        raise HTTPException(
            status_code=500,
            detail="Image analysis failed on the server. Please try again."
        )

    finally:
        if image_path and image_path.exists():
            image_path.unlink()
@router.post("/compare")
async def compare_models(file: UploadFile = File(...)):

    image_path = None

    try:
        content = await file.read()
        image_format = _validate_image_upload(content)
        extension = ".jpg" if image_format == "JPEG" else ".png"
        image_path = UPLOAD_DIR / f"{uuid4().hex}{extension}"

        image_path.write_bytes(content)

        results = {}

        for model_name in ("yolov8n", "yolov8s"):
            results[model_name] = detect_objects(
                str(image_path),
                model_name=model_name
            )

        return {
            "status": "success",
            "filename": file.filename,
            "comparison": results
        }

    except HTTPException:
        raise

    except (UnidentifiedImageError, OSError):
        raise HTTPException(
            status_code=400,
            detail="Invalid image file. Please upload a valid JPG or PNG image."
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        print(f"[VISION AI API] Compare error: {error}", flush=True)
        raise HTTPException(
            status_code=500,
            detail="Model comparison failed on the server. Please try again."
        )

    finally:
        if image_path and image_path.exists():
            image_path.unlink()
@router.post("/robustness")
async def analyze_robustness(file: UploadFile = File(...)):

    image_path = None

    try:
        content = await file.read()
        image_format = _validate_image_upload(content)
        extension = ".jpg" if image_format == "JPEG" else ".png"
        image_path = UPLOAD_DIR / f"{uuid4().hex}{extension}"

        image_path.write_bytes(content)

        result = run_robustness_experiment(str(image_path))

        return {
            "status": "success",
            "filename": file.filename,
            "experiments": result["experiments"]
        }

    except HTTPException:
        raise

    except (UnidentifiedImageError, OSError):
        raise HTTPException(
            status_code=400,
            detail="Invalid image file. Please upload a valid JPG or PNG image."
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        print(f"[VISION AI API] Robustness error: {error}", flush=True)
        raise HTTPException(
            status_code=500,
            detail="Robustness analysis failed on the server. Please try again."
        )

    finally:
        if image_path and image_path.exists():
            image_path.unlink()
@router.post("/diagnose-image")
async def diagnose_image(file: UploadFile = File(...)):
    print("[DIAGNOSE] Request received", flush=True)

    try:
        content = await file.read()

        print(
            f"[DIAGNOSE] Received {len(content)} bytes",
            flush=True
        )

        with Image.open(BytesIO(content)) as image:
            image.load()

            result = {
                "format": image.format,
                "mode": image.mode,
                "width": image.width,
                "height": image.height,
                "status": "image_read_successfully"
            }

        print("[DIAGNOSE] Image read successfully", flush=True)

        return result

    except (UnidentifiedImageError, OSError) as error:
        print(f"[DIAGNOSE] Image error: {error}", flush=True)

        raise HTTPException(
            status_code=400,
            detail="Image could not be opened."
        )
