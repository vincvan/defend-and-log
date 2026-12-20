resource "aws_cloudwatch_log_group" "api" {
  name = "/app/prod-api"
}

resource "aws_cloudtrail" "main" {
  name           = "main-trail"
  s3_bucket_name = aws_s3_bucket.audit_logs.id
}

resource "aws_s3_bucket" "audit_logs" {
  bucket = "acme-audit-logs-prod"
}

resource "aws_flow_log" "vpc" {
  vpc_id               = "vpc-123456"
  traffic_type         = "ALL"
  log_destination_type = "cloud-watch-logs"
  log_destination      = aws_cloudwatch_log_group.api.arn
}

resource "aws_lb" "public" {
  name               = "public-alb"
  load_balancer_type = "application"
}
