import sys
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.routers.detection import router as detection_router

app = FastAPI(
    title="VISION AI",
    description="Intelligent Object Detection & Image Analysis",
    version="1.0.0"
)
print(f"[VISION AI] Python runtime version: {sys.version}", flush=True)

# API Routes
app.include_router(detection_router)

# Static files
app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)

# HTML templates
templates = Jinja2Templates(directory="app/templates")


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
