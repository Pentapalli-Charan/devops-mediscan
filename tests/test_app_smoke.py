"""Smoke tests for MediScan configuration, launcher, model, and Grad-CAM."""

from pathlib import Path
import sys

from PIL import Image
import pytest
import torch
import yaml

from app import launcher
from src.models.efficientnet import CLASS_NAMES, NUM_CLASSES, build_model


def test_config_classes_match_model():
    config_path = Path("config/config.yaml")
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))

    assert config["classes"]["labels"] == CLASS_NAMES
    assert config["classes"]["num_classes"] == NUM_CLASSES
    assert config["model"]["architecture"] == "efficientnet_b0"


def test_launcher_starts_metrics_before_streamlit(monkeypatch):
    events = []

    def fake_start_metrics():
        events.append("metrics")

    def fake_cli_main():
        events.append(("streamlit", list(sys.argv)))

    monkeypatch.setattr(launcher, "start_metrics_server", fake_start_metrics)
    monkeypatch.setattr(launcher.cli, "main", fake_cli_main)
    monkeypatch.setattr(sys, "argv", ["python"])

    launcher.main()

    assert events[0] == "metrics"
    assert events[1][0] == "streamlit"
    assert events[1][1] == [
        "streamlit",
        "run",
        "app.py",
        "--server.address=0.0.0.0",
        "--server.port=8501",
    ]


def test_efficientnet_b0_forward_shape():
    model = build_model("config/config.yaml", architecture="efficientnet_b0", pretrained=False)
    model.eval()
    with torch.no_grad():
        logits = model(torch.randn(1, 3, 224, 224))
    assert logits.shape == (1, NUM_CLASSES)


def test_model_inference_and_gradcam_pipeline():
    pytest.importorskip("src.data.preprocessing_day3")
    ckpt_path = Path("models/checkpoints/efficientnet_b0_best.pth")
    if not ckpt_path.exists():
        pytest.skip("Model checkpoint is gitignored and not present in checkout.")

    from app.utils import (
        compute_gradcam_explanation,
        load_mediscan_model,
        preprocess_image_for_inference,
        run_model_inference,
        validate_and_load_image,
    )

    model, _ = load_mediscan_model(checkpoint_path=ckpt_path, device=torch.device("cpu"))
    sample_image = Image.new("RGB", (256, 256), color=(180, 120, 110))
    validated = validate_and_load_image(sample_image)
    tensor, resized_rgb = preprocess_image_for_inference(validated)

    prediction = run_model_inference(model, tensor, device=torch.device("cpu"))
    assert prediction["predicted_class"] in CLASS_NAMES
    assert 0.0 <= prediction["confidence"] <= 1.0
    assert abs(sum(prediction["probabilities"].values()) - 1.0) < 1e-4

    explanation = compute_gradcam_explanation(model, tensor, resized_rgb)
    assert explanation["heatmap"].shape == (224, 224)
    assert explanation["overlay"].shape == (224, 224, 3)
    assert explanation["target_class_name"] in CLASS_NAMES


def test_ensure_checkpoint_from_s3_downloads_when_missing(tmp_path, monkeypatch):
    pytest.importorskip("src.data.preprocessing_day3")
    from app.utils import ensure_checkpoint_from_s3

    calls = []

    class FakeS3Client:
        def download_file(self, bucket, key, filename):
            calls.append((bucket, key, filename))
            Path(filename).write_bytes(b"checkpoint-bytes")

    class FakeBoto3:
        @staticmethod
        def client(service_name, region_name=None):
            assert service_name == "s3"
            assert region_name == "eu-north-1"
            return FakeS3Client()

    monkeypatch.setitem(sys.modules, "boto3", FakeBoto3)
    monkeypatch.setenv("S3_BUCKET_NAME", "mediscan-models-charan-2026")
    monkeypatch.setenv("S3_MODEL_KEY", "efficientnet_b0_best.pth")
    monkeypatch.setenv("AWS_DEFAULT_REGION", "eu-north-1")

    target = tmp_path / "models" / "checkpoints" / "efficientnet_b0_best.pth"
    resolved = ensure_checkpoint_from_s3(target)

    assert resolved == target
    assert target.read_bytes() == b"checkpoint-bytes"
    assert calls == [("mediscan-models-charan-2026", "efficientnet_b0_best.pth", str(target))]

    # Second call should use existing local file without hitting S3 again
    ensure_checkpoint_from_s3(target)
    assert len(calls) == 1
