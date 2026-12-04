"""Launch Streamlit with the metrics endpoint ready before the first session."""

import sys

from streamlit.web import cli

from app.metrics import start_metrics_server


def main() -> None:
    start_metrics_server()
    sys.argv = [
        "streamlit",
        "run",
        "app.py",
        "--server.address=0.0.0.0",
        "--server.port=8501",
    ]
    cli.main()


if __name__ == "__main__":
    main()
