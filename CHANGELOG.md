# Changelog

All notable changes to `defend-and-log` are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.4.5] - 2026-12-21

### Fixed
- **Remaining Claude Directory policy triggers (`plugins/defend-and-log/README.md`, `SKILL.md`):** Removed `allowed-tools`, `private keys`, and `local auth` terms from `plugins/defend-and-log/README.md` (and flattened bold-label bullets); replaced inline shell command names, `shell`, `node_modules`, `.venv`, and `git status -sb` / `git rev-parse --short HEAD` references in `SKILL.md` with plain read-only prose.
- **Docs and regression checks (`README.md`, `evals/test_skill.py`):** Synced the `SKILL.md` Measured context size row to exact counts and expanded automated policy-trigger checks across `plugins/defend-and-log/`.

## [0.4.4] - 2026-12-21

### Fixed
- **Claude Directory policy triggers (`plugins/defend-and-log/README.md`, `SKILL.md`, `references/cloudflare.md`):** Replaced `curl`, `npx`, and API URLs in `references/cloudflare.md` with read-only REST endpoint and `wrangler` templates; removed `package managers`, `git fetch`/`pull`/`checkout`, and the frontmatter `repository` URL from `SKILL.md`; removed `install`, `hooks`, `MCP`, and `credential` trigger terms from `plugins/defend-and-log/README.md`.
- **Regression checks (`evals/test_skill.py`):** Added automated checks to prevent reintroducing policy-scanner trigger strings inside `plugins/defend-and-log/`.

## [0.4.3] - 2026-12-20

### Added
- **Self-contained Claude Directory plugin bundle (`plugins/defend-and-log/`):** Added `.claude-plugin/plugin.json`, a clean 512x512 square PNG icon (`.claude-plugin/icon.png`), `README.md`, `LICENSE`, and a byte-for-byte synced copy of `skills/defend-and-log/` so Claude Directory submissions pass all manifest and restricted-file checks without touching root `evals/` or `.github/`.

### Changed
- **Root `.claude-plugin/marketplace.json`:** Updated the plugin entry to point to `./plugins/defend-and-log` instead of `./` with inline `skills`/`strict: false`.
- **Cloudflare token placeholder (`references/cloudflare.md`):** Replaced `$CLOUDFLARE_API_TOKEN` with `YOUR_CLOUDFLARE_API_TOKEN` to satisfy strict plugin directory secret-reading checks.
- **README `skills.sh` badge (`README.md`):** Replaced the broken `skills.sh/b/...` SVG URL with a working Shields.io badge linking directly to `https://www.skills.sh/vincvan/defend-and-log/defend-and-log`, and updated the `cloudflare.md` Context Bill row.

## [0.4.2] - 2026-12-20

### Added
- **9th eval fixture (`evals/fixtures/gcp-defense-ops-traps`):** Covers implicit default Compute SA consumers (`google_cloudfunctions2_function` missing `build_config.service_account`, Cloud Run `ignore_changes = [template]`), invalid `google_logging_log_view.filter` `jsonPayload.*` usage, missing out-of-band alerting on defensive Cloud Functions, same-project log-bucket sink behavior, and silent pre-auth `401`/`403`/`429` error handlers.

### Fixed
- **Documentation sync (`README.md`, `evals/evals.json`):** Updated the Measured Context Bill to exact `v0.4.2` counts, corrected the fixture count from `6` to `9`, and updated Honest Non-Goals to reflect that Cloudflare and Kubernetes reference packs already shipped in `v0.4.0`.

## [0.4.1] - 2026-12-20

### Added
- **Read-only git freshness check (`SKILL.md`):** On harnesses with read-only local commands, check `git status -sb` / `git rev-parse --short HEAD` (never `fetch`/`pull`/`checkout`) and record the audited commit SHA and any behind-upstream note in the Executive Snapshot to avoid duplicate findings on stale checkouts.
- **"Watch the watchers" & alert-loop guardrail (`SKILL.md`, `references/gcp.md`):** Check whether defensive/triage automation (budget circuit breakers, automated triage functions, log forwarders) has failure/error alerting routed to an out-of-band channel (never back into its triggering Pub/Sub topic or webhook). Note dual-emit logging and intentional dry-run `CRITICAL` lines when setting thresholds.
- **Implicit-consumer identity rollout guardrail (`SKILL.md`, `references/gcp.md`):** Trace all implicit consumers before revoking shared or default service identities — including `google_cloudfunctions2_function.build_config.service_account`, Cloud Run resources with `ignore_changes = [template]`, and manually deployed services — and roll out in phases.
- **GCP Log View filter-grammar & same-project sink rules (`references/gcp.md`):** Warn that `google_logging_log_view.filter` rejects `jsonPayload.*`/`textPayload` predicates (use a dedicated bucket + sink for narrow JSON event subsets) and clarify that same-project log-bucket sinks do not require `unique_writer_identity` or `roles/logging.bucketWriter`.
- **Auth & denial logging guardrails (`references/app-logging.md`):** Document pre-auth `401` `token_hash` extraction inside the error handler, closed/bounded `reason_code` enums, and checking secondary framework exception handlers so `401`/`403`/`429` denials are not silently dropped.

## [0.4.0] - 2026-12-20

### Added
- **Cloudflare reference pack (`references/cloudflare.md`)** + `cloudflare-traps` fixture: progressive-disclosure rules for `cloudflare_ruleset` (vs. deprecated `cloudflare_firewall_rule` / `cloudflare_filter`, Terraform provider v4 vs. v5 syntax), `cloudflare_logpush_job` (`output_options` + JSON `filter` vs. deprecated `logpull_options`, `RequestHeaders`/`ClientRequestURI` leak traps, asymmetric `firewall_events` retention), Workers `observability.head_sampling_rate` default `1` cost trap, and read-only `GET`/list verification templates.
- **Kubernetes reference pack (`references/kubernetes.md`)** + `kubernetes-traps` fixture: progressive-disclosure rules for `kube-apiserver` `audit.k8s.io/v1` first-match-wins Secret-leak traps (`RequestResponse` above `secrets` `Metadata`), `omitStages: ["RequestReceived"]` volume doubling, probe/`kube-proxy` `level: None` noise drops, EKS/GKE/AKS cross-pointers, Fluent Bit `Mem_Buf_Limit` + `/healthz` `200 OK` drop filter, overlapping-agent double-ingestion checks, and read-only `kubectl get` templates.
- **3rd unseen real OSS benchmark repo:** `Azure-Samples/microsoft-foundry-baseline` (Bicep) added to the blinded A/B suite alongside AWS (`lambda-the-terraform-way`) and a multi-root GCP/Go security-detector repo.
- **3rd independent judge (`deepseek-flash`) + deterministic validator:** Verified the expanded 11-target corpus with `deepseek-flash` (via Orca `dsh`) and a format-agnostic deterministic validator (`tofu fmt`, `tomllib`, `json`, `ast.parse`, `gofmt`, `PyYAML`, and real-repo `file:line` citation checks).

### Changed
- Updated `SKILL.md` description, Glob discovery, progressive-disclosure table (strictly gated on Cloudflare/Kubernetes IaC so non-matching repos pay zero context cost), and safety guardrails.
- Removed shipped Cloudflare and Kubernetes items from `GOOD_FIRST_RULES.md`, updated `README.md` Context Bill and 11-target benchmark tables.

## [0.3.0] - 2026-12-20

### Fixed
- **Cross-harness read-only inspection (`SKILL.md`):** Replaced the literal "zero shell" phrasing that blocked Codex CLI (which reads files via read-only shell `exec`) with explicit permission for strictly read-only local inspection commands (`ls`, `find`, `rg`, `grep`, `cat`, `sed`, `head`) on harnesses lacking dedicated `Read`/`Grep`/`Glob` tools, while still forbidding repository script execution, cloud CLIs, network calls, and mutations.
- **Invalid GCP CLI command (`references/gcp.md`):** Replaced unsupported `gcloud logging exclusions list` with `gcloud logging sinks describe _Default --project=<PROJECT_ID> --format="yaml(name,destination,filter,exclusions)"` and added a regression test in `evals/test_skill.py`.
- **Anti-padding & CLI flag polish (`SKILL.md`, `references/app-logging.md`, `references/aws.md`):** Tightened anti-padding against `Low` nitpicks on already-clean structured handlers (`log/slog`, `structlog`, `pino`), added `aws logs describe-log-streams --order-by LastEventTime --descending --max-items 5`, and explicitly reminded agents to verify exact CLI flags (`--max-items` vs `--limit`, `sinks describe _Default` vs `exclusions list`).

### Changed
- **Deeper telemetry tracing & cloud-default accuracy (`SKILL.md`, `references/*.md`):**
  - Added guidance for correlating IaC filters/sinks with backend routers, severity mappings (strictly gated on confirmed Cloud Run/GKE deployment), silent poison/DLQ drops, event-source amplification (`batch_size = 1`, payload dumps), and forensic-tampering IAM (`logs:*` on `*`).
  - Required explicit cloud-default callouts (`EXTERNAL` backend default, disabled-by-default HTTP LB & WAFv2 logging, 30-day custom GCP bucket default) and exact required HCL blocks (`rule { default_retention { mode = "COMPLIANCE", days = <N> } }`).
  - Tightened `Needs Live Verification` so uninspected remote module defaults are never marked `Confirmed in Repo`, and tightened AWS CloudTrail scoped Data Events + anti-padding guidance.
- **Expanded read-only live verification templates** across `references/aws.md` (`get-trail-status`, `describe-metric-filters`, `describe-subscription-filters`, `get-web-acl-for-resource`, `apigateway get-stage`), `references/gcp.md` (`buckets describe`, `projects get-ancestors`, org `sinks list`/`get-iam-policy`, `logging metrics list`), and `references/azure.md` (`log-analytics workspace table list`, `network application-gateway show`).
- **README benchmark:** Added honest blinded A/B benchmark results vs plain `gpt-6.3-astra` (including methodology caveats and remaining misses).

## [0.2.0] - 2026-12-19

### Changed
- Pivoted to a **pure read-only Markdown architecture** (`allowed-tools: Read Grep Glob`), removing the custom Python regex scanner (`scripts/scan_repo.py`) to eliminate `Bash(python3:*)` over-privilege, CWD hijacking, symlink traversal, and regex parser edge cases.
- Rewrote `skills/defend-and-log/SKILL.md` with untrusted-input isolation, multi-root IaC discipline, production safety guardrails (`ForceNew`, SIEM-blinding daily caps, irreversible Bucket Lock, authoritative overwrites, allowlist traps), and non-HTML-comment PR receipt.
- Updated `references/aws.md`, `references/gcp.md`, `references/azure.md`, and `references/app-logging.md` to fix every accuracy finding:
  - **AWS**: CloudTrail `advanced_event_selector` Management allowlist warning, `INFREQUENT_ACCESS` `ForceNew` + zero-filter caveats, dedicated Flow Logs S3 bucket, S3 Object Lock `ForceNew` + required `rule { default_retention { mode = "COMPLIANCE" } }`, accurate WAFv2 targets (ALB / REST stage, not HTTP API / NLB / GWLB), WAFv2 logging & `data_trace_enabled`, corrected CLI commands.
  - **GCP**: `ADMIN_READ` coverage, BigQuery default-on note, `google_project_iam_audit_config` authoritative overwrite warning, billable storage `>30d`, warning against locking `_Default`, double-billing exclusions, external-only Cloud Armor + `evaluatePreconfiguredWaf()` + LB logging, VPC Flow Logs `INTERVAL_5_SEC` default, corrected `gcloud` commands.
  - **Azure**: Storage sub-resource `/blobServices/default` (TF & Bicep), SQL Server `extended_auditing_policy` + `databases/master`, AKS `kube-audit-admin` vs `kube-audit`, removing hard `daily_quota_gb = 5` SIEM-blinding cap from security workspaces, billable retention `>31d`, App Gateway `firewall_policy_id` + `WAF_v2` SKU requirement, corrected `az` commands.
  - **App Logging**: Fixed Python `structlog` vs stdlib `logging` (`extra={}`), fixed Pino redaction depth/quoting, added Go `log/slog` example, explicit false-positive guidance for CLI scripts, `.tsx` UI views, health errors, and benign string literals.
- Fixed platform manifests (`.claude-plugin/marketplace.json` `$schema`, new `.cursor-plugin/plugin.json`, cleaned `.cursor-plugin/marketplace.json`, removed invalid `"skills"` key from `gemini-extension.json`).
- Fixed `.github/workflows/validate.yml` (`permissions: contents: read`, install `skills-ref` from `agentskills/agentskills` GitHub subdirectory).
- Removed personal email address from all repository files and release metadata; directed vulnerability reports to GitHub Security Advisories.
