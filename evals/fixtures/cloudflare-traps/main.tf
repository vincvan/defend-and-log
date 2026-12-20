resource "cloudflare_record" "api" {
  zone_id = var.zone_id
  name    = "api"
  content = "203.0.113.10"
  type    = "A"
  proxied = true
}

resource "cloudflare_logpush_job" "http_all" {
  enabled          = true
  zone_id          = var.zone_id
  name             = "all-http-requests"
  dataset          = "http_requests"
  destination_conf = "s3://acme-cf-logs?region=eu-central-1"
  logpull_options  = "fields=RayID,ClientIP,ClientRequestURI,RequestHeaders,EdgeResponseStatus&timestamps=rfc3339&sample_rate=1"
}
