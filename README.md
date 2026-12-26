# VISION AI
### Intelligent Object Detection & Image Analysis

VISION AI is an academic computer vision project developed at Arak University of Technology.

The application uses YOLOv8 deep learning models to detect objects in images, compare model performance, and evaluate model behavior under different image conditions.

## Features

- Upload JPG and PNG images.
- Object detection using YOLOv8n and YOLOv8s.
- Display bounding boxes, object labels, and confidence scores.
- Compare two YOLOv8 models.
- Analyze robustness under Gaussian noise, low brightness, and Gaussian blur.
- Display results using tables and charts.
- English and Persian user interface.

## Technologies

- Python
- FastAPI
- Ultralytics YOLOv8
- OpenCV
- NumPy
- Pillow
- HTML, CSS, JavaScript
- Chart.js

## Developers

- Mohammadreza Karampour
- Nazanin Ashoori

## Institution

Arak University of Technology

## Project Structure

- app/routers/ - API endpoints
- app/services/ - Object detection and image processing
- app/templates/ - HTML templates
- app/static/ - CSS and JavaScript files
- research/ - Research materials
- uploads/ - Temporary uploaded images
- weights/ - YOLO model weights

## Installation

Clone the repository:

    git clone https://github.com/Mohammadrezakp/VISION_AI.git
    cd VISION_AI

Create a virtual environment:

    python3 -m venv .venv
    source .venv/bin/activate

Install dependencies:

    pip install -r requirements.txt

Download the official YOLOv8 model weights:

    mkdir -p weights
    wget https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8n.pt -P weights/
    wget https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8s.pt -P weights/

The weights/ directory should contain:

    weights/yolov8n.pt
    weights/yolov8s.pt

Run the application:

    python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

Open the application:

    http://127.0.0.1:8000

API documentation:

    http://127.0.0.1:8000/docs

## Notes

- The application currently uses CPU inference.
- Robustness experiments evaluate model behavior under selected image transformations.
- Confidence scores should not be interpreted as detection accuracy.
- Results depend on the input image and execution environment.
- Tested versions of the main dependencies are listed in requirements-lock.txt.
- PyTorch and Torchvision installation may require hardware-specific configuration.
