terraform {
  required_version = ">= 1.5.0"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

module "bigquery" {
  source      = "../../modules/bigquery"
  project_id  = var.project_id
  region      = var.region
  environment = "dev"
}

module "vertex_ai" {
  source      = "../../modules/vertex_ai"
  project_id  = var.project_id
  region      = var.region
  environment = "dev"
}

variable "project_id" {
  type = string
}

variable "region" {
  type    = string
  default = "us-central1"
}
