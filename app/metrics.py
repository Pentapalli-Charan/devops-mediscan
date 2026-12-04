"""Prometheus metrics for MediScan inference."""

from threading import Lock

from prometheus_client import Counter, Histogram, start_http_server

INFERENCE_REQUESTS = Counter(
    "mediscan_inference_requests_total",
    "Number of model inference attempts.",
    labelnames=("status",),
)
INFERENCE_DURATION = Histogram(
    "mediscan_inference_duration_seconds",
    "Time spent running model inference.",
)
PREDICTIONS = Counter(
    "mediscan_predictions_total",
    "Number of successful predictions by class.",
    labelnames=("class_name",),
)

_server_lock = Lock()
_server_started = False


def start_metrics_server(port: int = 8000) -> None:
    """Start the Prometheus scrape endpoint once per application process."""
    global _server_started
    with _server_lock:
        if not _server_started:
            start_http_server(port=port, addr="0.0.0.0")  # nosec B104 - Prometheus scrapes across container network
            _server_started = True


def record_inference(
    duration_seconds: float,
    status: str,
    predicted_class: str = "",
) -> None:
    """Record inference outcome and duration without recording image data."""
    INFERENCE_REQUESTS.labels(status=status).inc()
    INFERENCE_DURATION.observe(duration_seconds)
    if status == "success":
        PREDICTIONS.labels(class_name=predicted_class).inc()
