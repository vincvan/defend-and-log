resource "google_project_iam_audit_config" "storage" {
  project = "clean-project"
  service = "storage.googleapis.com"

  audit_log_config {
    log_type = "ADMIN_READ"
  }
  audit_log_config {
    log_type = "DATA_WRITE"
  }
}

resource "google_storage_bucket" "data" {
  name     = "clean-data-bucket"
  location = "EU"
}

resource "google_logging_project_bucket_config" "security_audit" {
  project        = "clean-project"
  location       = "global"
  bucket_id      = "security-audit"
  retention_days = 365
  locked         = true
}

resource "google_logging_project_sink" "security_archive" {
  name                   = "security-archive"
  destination            = "logging.googleapis.com/projects/clean-project/locations/global/buckets/security-audit"
  filter                 = "logName:\"cloudaudit.googleapis.com\" OR severity>=WARNING"
  unique_writer_identity = true
}

resource "google_logging_project_exclusion" "drop_healthchecks" {
  name        = "drop-healthcheck-200"
  description = "Drop routine 200 OK health checks from _Default"
  filter      = "httpRequest.requestUrl:\"/healthz\" AND httpRequest.status=200"
}

resource "google_compute_backend_service" "api" {
  name                  = "api-backend"
  load_balancing_scheme = "EXTERNAL_MANAGED"
  protocol              = "HTTP"
  security_policy       = "projects/clean-project/global/securityPolicies/edge-waf"

  log_config {
    enable      = true
    sample_rate = 0.5
  }
}

resource "google_compute_subnetwork" "main" {
  name          = "main-subnet"
  region        = "europe-west1"
  ip_cidr_range = "10.0.0.0/24"

  log_config {
    aggregation_interval = "INTERVAL_5_MIN"
    flow_sampling        = 0.2
    metadata             = "INCLUDE_ALL_METADATA"
  }
}

resource "aws_cloudwatch_log_group" "api" {
  name              = "/app/clean-api"
  retention_in_days = 90
}

resource "aws_s3_bucket" "audit_logs" {
  bucket              = "acme-clean-audit-logs"
  object_lock_enabled = true
}

resource "aws_s3_bucket_versioning" "audit_logs" {
  bucket = aws_s3_bucket.audit_logs.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_object_lock_configuration" "audit_logs" {
  bucket = aws_s3_bucket.audit_logs.id
  rule {
    default_retention {
      mode = "COMPLIANCE"
      days = 365
    }
  }
  depends_on = [aws_s3_bucket_versioning.audit_logs]
}

resource "aws_s3_bucket" "flow_logs" {
  bucket = "acme-clean-flow-logs"
}

resource "aws_cloudtrail" "main" {
  name                          = "clean-account-trail"
  s3_bucket_name                = aws_s3_bucket.audit_logs.id
  is_multi_region_trail         = true
  include_global_service_events = true
  enable_log_file_validation    = true
  enable_logging                = true

  advanced_event_selector {
    name = "management-events"
    field_selector {
      field  = "eventCategory"
      equals = ["Management"]
    }
  }

  advanced_event_selector {
    name = "sensitive-s3-data-events"
    field_selector {
      field  = "eventCategory"
      equals = ["Data"]
    }
    field_selector {
      field  = "resources.type"
      equals = ["AWS::S3::Object"]
    }
    field_selector {
      field       = "resources.ARN"
      starts_with = ["${aws_s3_bucket.audit_logs.arn}/"]
    }
  }
}

resource "aws_flow_log" "vpc" {
  vpc_id                   = "vpc-clean"
  traffic_type             = "ALL"
  log_destination_type     = "s3"
  log_destination          = aws_s3_bucket.flow_logs.arn
  max_aggregation_interval = 600

  destination_options {
    file_format        = "parquet"
    per_hour_partition = true
  }
}

resource "aws_lb" "public" {
  name               = "clean-alb"
  load_balancer_type = "application"
  internal           = false
}

resource "aws_wafv2_web_acl_association" "public" {
  resource_arn = aws_lb.public.arn
  web_acl_arn  = "arn:aws:wafv2:eu-central-1:111122223333:regional/webacl/edge/abc"
}

resource "azurerm_log_analytics_workspace" "sec" {
  name                = "law-security-clean"
  location            = "westeurope"
  resource_group_name = "rg-clean"
  sku                 = "PerGB2018"
  retention_in_days   = 90
  daily_quota_gb      = -1
}

resource "azurerm_key_vault" "main" {
  name                = "kv-clean"
  location            = "westeurope"
  resource_group_name = "rg-clean"
  tenant_id           = "00000000-0000-0000-0000-000000000000"
  sku_name            = "standard"
}

resource "azurerm_monitor_diagnostic_setting" "kv_audit" {
  name                       = "kv-audit-to-law"
  target_resource_id         = azurerm_key_vault.main.id
  log_analytics_workspace_id = azurerm_log_analytics_workspace.sec.id

  enabled_log {
    category = "AuditEvent"
  }
}

resource "azurerm_storage_account" "data" {
  name                     = "stcleandata"
  resource_group_name      = "rg-clean"
  location                 = "westeurope"
  account_tier             = "Standard"
  account_replication_type = "LRS"
}

resource "azurerm_monitor_diagnostic_setting" "blob_audit" {
  name                       = "blob-audit-to-law"
  target_resource_id         = "${azurerm_storage_account.data.id}/blobServices/default"
  log_analytics_workspace_id = azurerm_log_analytics_workspace.sec.id

  enabled_log {
    category = "StorageWrite"
  }
  enabled_log {
    category = "StorageDelete"
  }
}
