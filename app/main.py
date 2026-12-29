import sys
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.routers.detection import router as detection_router

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"

app = FastAPI(
    title="VISION AI",
    description="Intelligent Object Detection & Image Analysis",
    version="1.0.0"
)
print(f"[VISION AI] Python runtime version: {sys.version}", flush=True)

# API Routes
app.include_router(detection_router)

# Static files
# Runflare's Nginx intercepts /static/ (and /media/) before requests reach FastAPI,
# so serve assets under /assets/ (which proxies to FastAPI). Keep /static/ for local compatibility.
app.mount(
    "/assets",
    StaticFiles(directory=str(STATIC_DIR)),
    name="assets"
)

app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR)),
    name="static"
)

# HTML templates
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "project": "VISION AI"
        }
    )


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "project": "VISION AI"
    }
