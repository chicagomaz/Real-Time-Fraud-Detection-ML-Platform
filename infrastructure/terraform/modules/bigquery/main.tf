resource "google_bigquery_dataset" "feature_store" {
  dataset_id    = "feature_store"
  friendly_name = "ML Feature Store"
  description   = "Centralized feature store for fraud detection ML models"
  location      = var.region
  project       = var.project_id

  labels = {
    environment = var.environment
    managed_by  = "terraform"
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
