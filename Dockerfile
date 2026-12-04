FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    STREAMLIT_SERVER_HEADLESS=true \
    STREAMLIT_SERVER_ADDRESS=0.0.0.0 \
    STREAMLIT_SERVER_PORT=8501

WORKDIR /app

COPY requirements-deployment.txt .
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir torch torchvision \
        --index-url https://download.pytorch.org/whl/cpu \
        --extra-index-url https://pypi.org/simple \
    && pip install --no-cache-dir -r requirements-deployment.txt \
    && useradd --create-home --uid 10001 mediscan

COPY --chown=mediscan:mediscan app.py ./
COPY --chown=mediscan:mediscan app ./app
COPY --chown=mediscan:mediscan src ./src
COPY --chown=mediscan:mediscan config ./config
COPY --chown=mediscan:mediscan models/checkpoints/efficientnet_b0_best.pth ./models/checkpoints/efficientnet_b0_best.pth

USER mediscan

EXPOSE 8501 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health', timeout=3)"

CMD ["python", "-m", "app.launcher"]
