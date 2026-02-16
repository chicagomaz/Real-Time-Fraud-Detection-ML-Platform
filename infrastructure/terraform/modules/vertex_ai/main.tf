resource "google_vertex_ai_endpoint" "fraud_detection" {
  name         = "fraud-detection-endpoint"
  display_name = "Fraud Detection Model Endpoint"
  location     = var.region
  project      = var.project_id

  labels = {
    environment = var.environment
  }
}

variable "project_id" {
  type = string
}

variable "region" {
  type    = string
  default = "us-central1"
}

variable "environment" {
  type    = string
  default = "dev"
}
