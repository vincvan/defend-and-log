resource "google_project_iam_member" "viewer" {
  project = "demo-project"
  role    = "roles/viewer"
  member  = "user:ops@example.com"
}

resource "google_storage_bucket" "data" {
  name     = "demo-data-bucket"
  location = "EU"
}

resource "google_compute_backend_service" "api" {
  name     = "api-backend"
  protocol = "HTTP"
}

resource "google_compute_subnetwork" "main" {
  name          = "main-subnet"
  region        = "europe-west1"
  ip_cidr_range = "10.0.0.0/24"

  log_config {
    aggregation_interval = "INTERVAL_5_SEC"
    flow_sampling        = 1.0
    metadata             = "INCLUDE_ALL_METADATA"
  }
}

resource "google_logging_project_bucket_config" "audit" {
  project   = "demo-project"
  location  = "global"
  bucket_id = "security-audit"
}
