variable "mediscan_image" {
  description = "Docker image for the MediScan application."
  type        = string
  default     = "mediscan:local"
}

variable "mediscan_web_port" {
  description = "Host port for MediScan Streamlit UI."
  type        = number
  default     = 28501
}

variable "mediscan_metrics_port" {
  description = "Host port for MediScan Prometheus metrics."
  type        = number
  default     = 28000
}

variable "prometheus_port" {
  description = "Host port for Prometheus."
  type        = number
  default     = 29090
}

variable "grafana_port" {
  description = "Host port for Grafana."
  type        = number
  default     = 23000
}

variable "grafana_admin_password" {
  description = "Admin password for local Grafana."
  type        = string
  default     = "admin"
  sensitive   = true
}
