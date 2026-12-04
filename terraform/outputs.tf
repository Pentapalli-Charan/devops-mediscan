output "mediscan_url" {
  description = "MediScan Streamlit web UI URL."
  value       = "http://localhost:${var.mediscan_web_port}"
}

output "metrics_url" {
  description = "MediScan Prometheus metrics URL."
  value       = "http://localhost:${var.mediscan_metrics_port}/metrics"
}

output "prometheus_url" {
  description = "Prometheus UI URL."
  value       = "http://localhost:${var.prometheus_port}"
}

output "grafana_url" {
  description = "Grafana UI URL."
  value       = "http://localhost:${var.grafana_port}"
}
