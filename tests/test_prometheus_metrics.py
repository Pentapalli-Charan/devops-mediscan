from prometheus_client import generate_latest

from app.metrics import record_inference


def test_record_inference_exports_success_and_class_metrics():
    record_inference(0.25, status="success", predicted_class="mel")

    metrics = generate_latest().decode("utf-8")

    assert 'mediscan_inference_requests_total{status="success"}' in metrics
    assert 'mediscan_predictions_total{class_name="mel"}' in metrics


def test_record_inference_exports_errors_without_prediction_label():
    record_inference(0.1, status="error")

    metrics = generate_latest().decode("utf-8")

    assert 'mediscan_inference_requests_total{status="error"}' in metrics
