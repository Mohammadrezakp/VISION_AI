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

ALLOWED_TYPES = {"image/jpeg", "image/png"}

AVAILABLE_MODELS = {"yolov8n", "yolov8s"}


@router.post("/analyze")
async def analyze_image(
    file: UploadFile = File(...),
    model_name: str = Form("yolov8n")
):
    print("[VISION AI API] Analyze request received", flush=True)
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Only JPG and PNG images are supported."
        )

    if model_name not in AVAILABLE_MODELS:
        raise HTTPException(
            status_code=400,
            detail="Invalid model selection."
        )

    filename = f"{uuid4().hex}.jpg"
    image_path = UPLOAD_DIR / filename

    try:
        content = await file.read()

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Empty image."
            )

        image_path.write_bytes(content)

        with Image.open(image_path) as image:
            image.verify()

        result = detect_objects(
            str(image_path),
            model_name=model_name
        )

        return {
            "status": "success",
            "filename": file.filename,
            "result": result
        }

    except (UnidentifiedImageError, OSError):
        raise HTTPException(
            status_code=400,
            detail="Invalid image file."
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    finally:
        if image_path.exists():
            image_path.unlink()
@router.post("/compare")
async def compare_models(file: UploadFile = File(...)):

    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Only JPG and PNG images are supported."
        )

    filename = f"{uuid4().hex}.jpg"
    image_path = UPLOAD_DIR / filename

    try:
        content = await file.read()

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Empty image."
            )

        image_path.write_bytes(content)

        with Image.open(image_path) as image:
            image.verify()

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

    except (UnidentifiedImageError, OSError):
        raise HTTPException(
            status_code=400,
            detail="Invalid image file."
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    finally:
        if image_path.exists():
            image_path.unlink()
@router.post("/robustness")
async def analyze_robustness(file: UploadFile = File(...)):

    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Only JPG and PNG images are supported."
        )

    filename = f"{uuid4().hex}.jpg"
    image_path = UPLOAD_DIR / filename

    try:
        content = await file.read()

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Empty image."
            )

        image_path.write_bytes(content)

        with Image.open(image_path) as image:
            image.verify()

        result = run_robustness_experiment(str(image_path))

        return {
            "status": "success",
            "filename": file.filename,
            "experiments": result["experiments"]
        }

    except (UnidentifiedImageError, OSError):
        raise HTTPException(
            status_code=400,
            detail="Invalid image file."
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    finally:
        if image_path.exists():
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
