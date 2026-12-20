variable "log_retention_days" {
  type = number
}

module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "5.0.0"
  name    = "demo-vpc"
}

resource "aws_cloudwatch_log_group" "api" {
  name              = "/app/external-vars"
  retention_in_days = var.log_retention_days
}

resource "aws_s3_bucket" "data" {
  bucket = "demo-data-bucket-external"
}
