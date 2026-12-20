terraform {
  required_version = ">= 1.5"
}

provider "google" {
  project = "acme-prod"
  region  = "europe-west3"
}

resource "google_pubsub_topic" "security_alerts" {
  name = "security-alerts"
}

# Excessive roles granted to the default Compute Engine service account.
resource "google_project_iam_member" "default_compute_secret_accessor" {
  project = "acme-prod"
  role    = "roles/secretmanager.secretAccessor"
  member  = "serviceAccount:123456789012-compute@developer.gserviceaccount.com"
}

resource "google_project_iam_member" "default_compute_sql_client" {
  project = "acme-prod"
  role    = "roles/cloudsql.client"
  member  = "serviceAccount:123456789012-compute@developer.gserviceaccount.com"
}

# Cloud Run service still running as the default Compute SA with ignore_changes on template.
resource "google_cloud_run_v2_service" "api" {
  name     = "api-service"
  location = "europe-west3"

  template {
    service_account = "123456789012-compute@developer.gserviceaccount.com"
    containers {
      image = "europe-west3-docker.pkg.dev/acme-prod/app/api:latest"
    }
  }

  lifecycle {
    ignore_changes = [template]
  }
}

# Defensive Cloud Function v2:
# - build_config omits service_account (implicitly builds using the default Compute SA)
# - Triggered by security_alerts Pub/Sub topic
# - No Cloud Monitoring log-based metric or alert policy watches its failures
resource "google_cloudfunctions2_function" "security_responder" {
  name     = "security-responder"
  location = "europe-west3"

  build_config {
    runtime     = "python312"
    entry_point = "handle_alert"
    source {
      storage_source {
        bucket = "acme-prod-function-sources"
        object = "security-responder.zip"
      }
    }
  }

  service_config {
    service_account_email = "security-responder@acme-prod.iam.gserviceaccount.com"
    max_instance_count    = 2
  }

  event_trigger {
    trigger_region = "europe-west3"
    event_type     = "google.cloud.pubsub.topic.v1.messagePublished"
    pubsub_topic   = google_pubsub_topic.security_alerts.id
    retry_policy   = "RETRY_POLICY_DO_NOT_RETRY"
  }
}

# Same-project custom log bucket (366-day retention) and sink (no writer IAM needed for same-project bucket).
resource "google_logging_project_bucket_config" "audit_bucket" {
  project        = "acme-prod"
  location       = "global"
  bucket_id      = "acme-secret-audit"
  retention_days = 366
}

resource "google_logging_project_sink" "secret_audit" {
  name        = "acme-secret-audit-sink"
  project     = "acme-prod"
  destination = "logging.googleapis.com/projects/acme-prod/locations/global/buckets/${google_logging_project_bucket_config.audit_bucket.bucket_id}"
  filter      = "protoPayload.serviceName=\"secretmanager.googleapis.com\""
}

# Trap: google_logging_log_view.filter only allows a restricted grammar (LOG_ID/SOURCE/resource.type/operation.id),
# NOT jsonPayload.* fields.
resource "google_logging_log_view" "responder_view" {
  name        = "responder-unusual-access"
  bucket      = google_logging_project_bucket_config.audit_bucket.id
  location    = "global"
  project     = "acme-prod"
  filter      = "jsonPayload.event=\"unusual_access\""
  description = "Intended view for automated responder reads"
}
