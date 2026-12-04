resource "docker_network" "mediscan" {
  name = "mediscan-tf-net"
}

resource "docker_volume" "prometheus_data" {
  name = "mediscan-tf-prometheus-data"
}

resource "docker_volume" "grafana_data" {
  name = "mediscan-tf-grafana-data"
}

resource "docker_container" "mediscan" {
  name  = "mediscan-tf-app"
  image = var.mediscan_image

  networks_advanced {
    name    = docker_network.mediscan.name
    aliases = ["mediscan"]
  }

  ports {
    internal = 8501
    external = var.mediscan_web_port
  }

  ports {
    internal = 8000
    external = var.mediscan_metrics_port
  }

  restart = "unless-stopped"
}

resource "docker_container" "prometheus" {
  name  = "mediscan-tf-prometheus"
  image = "prom/prometheus:v2.55.1"

  depends_on = [docker_container.mediscan]

  networks_advanced {
    name    = docker_network.mediscan.name
    aliases = ["prometheus"]
  }

  ports {
    internal = 9090
    external = var.prometheus_port
  }

  volumes {
    host_path      = abspath("${path.module}/../monitoring/prometheus.yml")
    container_path = "/etc/prometheus/prometheus.yml"
    read_only      = true
  }

  volumes {
    volume_name    = docker_volume.prometheus_data.name
    container_path = "/prometheus"
  }

  restart = "unless-stopped"
}

resource "docker_container" "grafana" {
  name  = "mediscan-tf-grafana"
  image = "grafana/grafana:11.4.0"

  depends_on = [docker_container.prometheus]

  networks_advanced {
    name    = docker_network.mediscan.name
    aliases = ["grafana"]
  }

  ports {
    internal = 3000
    external = var.grafana_port
  }

  env = [
    "GF_SECURITY_ADMIN_USER=admin",
    "GF_SECURITY_ADMIN_PASSWORD=${var.grafana_admin_password}",
    "GF_USERS_ALLOW_SIGN_UP=false",
  ]

  volumes {
    volume_name    = docker_volume.grafana_data.name
    container_path = "/var/lib/grafana"
  }

  volumes {
    host_path      = abspath("${path.module}/../monitoring/grafana/provisioning")
    container_path = "/etc/grafana/provisioning"
    read_only      = true
  }

  volumes {
    host_path      = abspath("${path.module}/../monitoring/grafana/dashboards")
    container_path = "/var/lib/grafana/dashboards"
    read_only      = true
  }

  restart = "unless-stopped"
}
