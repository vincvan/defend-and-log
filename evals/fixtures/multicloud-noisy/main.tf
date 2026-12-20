resource "google_logging_project_bucket_config" "audit" {
  project   = "noisy-project"
  location  = "global"
  bucket_id = "audit"
}

resource "aws_cloudwatch_log_group" "api" {
  name = "/app/noisy"
}
