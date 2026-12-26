# The inference server (backend/main.py), CPU build of PyTorch. Build context: the repository root (docker-compose.yml).
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 FP_HOST=0.0.0.0

RUN pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu torch torchvision \
 && pip install --no-cache-dir numpy opencv-python-headless fastapi uvicorn python-multipart

WORKDIR /app
COPY tools/ tools/
COPY backend/ backend/
COPY weights/r50v2_1024.pt weights/r50v2_1024.pt

EXPOSE 9003
CMD ["python", "backend/main.py"]
