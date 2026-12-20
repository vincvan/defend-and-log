# Good First Rules & Contribution Wishlist

Want to add a silent cloud logging trap, defense gap, or cost blowup rule to `references/`? Contributions should stay concise, cloud-accurate (with explicit `ForceNew` / billing warnings), and backed by an eval rubric case.

## High-Value Reference Packs Wanted

- **Snowflake & BigQuery**: Query-audit retention, export policies, and cost caps on diagnostic/audit tables.
- **Vercel & Supabase**: Edge log drains, Postgres audit logging (`pgaudit`), Auth event logging retention and webhook signature failure logging.
- **Datadog / OpenTelemetry Collector**: Processor drop/sampling rules for health checks and high-cardinality attributes before egress to billable ingest.
- **AWS / GCP / Azure Deepening**:
  - AWS Bedrock invocation logging (audit vs. prompt/response privacy & cost)
  - Route 53 Resolver Query Logging & S3/ALB Access Logs
  - GCP Cloud NAT, Firewall Rule, and Cloud DNS query logging
  - Azure Data Collection Rule (DCR) transformations & Basic/Auxiliary table plans

## Rule Contribution Template

Include all four parts in your pull request:

1. **Bad snippet** (minimal IaC or app code demonstrating the trap — zero real or realistic-looking secrets).
2. **Good snippet** (verified, copy-pasteable fix with cost/noise scoping and exact resource targets).
3. **Safety / Cost caveat**: Classify as `Free / Included` (genuinely zero incremental cost), `Low-cost high-signal`, or `High-volume (scope/sample carefully)`. Flag any `ForceNew`, irreversible lock, authoritative overwrite, or SIEM-blinding hazards.
4. **Eval rubric case**: Update `evals/evals.json` (and add/update a minimal fixture under `evals/fixtures/`) with `must_catch` and `must_avoid` expectations.
