# defend-and-log

A read-only skill for AI coding agents that finds missing cloud audit logs, weak defense defaults, and runaway logging costs in your repo before they reach production. It reads your infrastructure-as-code and backend code locally with zero scripts, zero credentials, and zero network calls.

![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)
![Pure Read-Only: Zero Scripts](https://img.shields.io/badge/tools-Read%20%7C%20Grep%20%7C%20Glob-brightgreen.svg)
![Version: v0.4.4](https://img.shields.io/badge/version-v0.4.4-informational.svg)
[![skills.sh](https://img.shields.io/badge/skills.sh-Gen%20%7C%20Socket%20%7C%20Snyk%20Pass-brightgreen.svg)](https://www.skills.sh/vincvan/defend-and-log/defend-and-log)

> **Blinded benchmark vs. plain `gpt-6.3-astra`** ([11 repos](#benchmark-results)): **8 wins, 3 ties, 0 losses** (DeepSeek judge) · **150/150 valid `file:line` citations** · **42% faster** · **43% fewer output tokens**

## What it does

Static scanners like Checkov and Trivy check individual config resources well. `defend-and-log` focuses on the defense and logging gaps that single-file linters and plain AI prompts miss:

- Spots off-by-default audit logs before an incident hits, including S3 and Lambda data events, GCP Data Access logs, Azure Storage blob logs, and load balancer or WAF logging.
- Connects application code to cloud spend, catching `DEBUG` or raw request-body dumps feeding CloudWatch log groups that never expire, unfiltered GCP sinks, or expensive Azure Analytics tables, along with silent `401`/`403`/`429` error handlers.
- Blocks common AI-suggested Terraform fixes that break production or blind alerts, such as changing `log_group_class` on an existing CloudWatch log group (`ForceNew`, which destroys existing logs and turns off metric filters), dropping CloudTrail Management events inside `advanced_event_selector`, or capping a Sentinel workspace with a low `daily_quota_gb`.
- Labels every finding `Confirmed in Repo`, `Needs Live Verification` (with read-only CLI commands you can run yourself), or `Not Measured`, so the agent stops guessing org-level policies or inventing dollar savings.

### Example before and after (AWS Terraform)

```diff
 resource "aws_cloudwatch_log_group" "api" {
   name = "/app/prod-api"
+  retention_in_days = 90
 }

 resource "aws_flow_log" "vpc" {
   vpc_id               = aws_vpc.main.id
   traffic_type         = "ALL"
-  log_destination_type = "cloud-watch-logs"
-  log_destination      = aws_cloudwatch_log_group.flow.arn
-  iam_role_arn         = aws_iam_role.flow_logs.arn
+  log_destination_type     = "s3"
+  log_destination          = aws_s3_bucket.flow_logs.arn
+  max_aggregation_interval = 600
+  destination_options {
+    file_format        = "parquet"
+    per_hour_partition = true
+  }
 }
```

The patch keeps `log_group_class` on `STANDARD` so Terraform does not recreate the existing log group or disable metric filters, and sends VPC Flow Logs to a separate S3 Parquet bucket instead of CloudWatch Logs or the CloudTrail bucket.

Sample output on `evals/fixtures/aws-traps`:

```text
Executive Snapshot: clouds=[aws], iac=[terraform], runtimes=[typescript]
- [Confirmed in Repo]     [Free / Included]       main.tf:1   CloudWatch log group missing retention_in_days (Never Expire default)
- [Confirmed in Repo]     [High-volume (scope)]   main.tf:14  VPC Flow Logs send ALL traffic to CloudWatch Logs -> dedicated S3 Parquet bucket
- [Confirmed in Repo]     [Low-cost high-signal]  main.tf:5   CloudTrail missing multi-region/validation/selectors (keep Management selector)
- [Confirmed in Repo]     [Free / Included]       server.ts:6 console.log dumps raw req.body; hardcoded level: "debug"
- [Needs Live Verif.]     [Low-cost high-signal]  Org-level GuardDuty/CloudTrail status (see read-only AWS CLI checks)
```

---

## Install

Works with Claude Code, Codex, Cursor, Copilot, Gemini CLI, Antigravity, and OpenCode:

```bash
npx skills add vincvan/defend-and-log
```

Pinned copy install (use `@<40-char-commit-sha>` instead of a tag for strict immutability):

```bash
npx skills add vincvan/defend-and-log@v0.4.4 --copy
```

<details>
<summary><b>Claude Code</b></summary>

```text
/plugin install defend-and-log --marketplace vincvan/defend-and-log
```

Or in two steps:

```text
/plugin marketplace add vincvan/defend-and-log
/plugin install defend-and-log@vincvan-defend-and-log
```

</details>

<details>
<summary><b>Cursor</b></summary>

Import `https://github.com/vincvan/defend-and-log` through Cursor's plugin marketplace (`.cursor-plugin/marketplace.json` and `.cursor-plugin/plugin.json`), or run `npx skills add vincvan/defend-and-log --agent cursor`.

</details>

<details>
<summary><b>Gemini CLI</b></summary>

```bash
gemini extensions install https://github.com/vincvan/defend-and-log
```

Gemini CLI loads `skills/defend-and-log/SKILL.md` from the extension root automatically.

</details>

<details>
<summary><b>Codex CLI, GitHub Copilot, and Antigravity</b></summary>

```bash
npx skills add vincvan/defend-and-log --copy
```

Installs to `.agents/skills/defend-and-log/`.

</details>

### First prompt to run

> Run `defend-and-log` on this repository. Report blind spots, log cost traps, joint IaC and app correlations, and read-only CLI checks. Do not modify files yet.

---

## Supported stacks

Provider reference files load only when the matching stack appears in your repository.

| Stack | Blind spots checked | Cost and safety guardrails |
| --- | --- | --- |
| **App code** (Python, Node, TypeScript, Go) | Unstructured `print`/`console.log`, raw auth or body logging, silent `401`/`403`/`429` and webhook failures | Env-gated `DEBUG`, quiet `200 OK` health checks, pre-auth `token_hash` and bounded `reason_code` enums |
| **AWS** | CloudTrail multi-region and scoped Data Events, S3 Object Lock `COMPLIANCE`, WAFv2 on external ALBs and REST API stages, EKS logs, GuardDuty | Keep `Management` in `advanced_event_selector`, `ForceNew` warnings on `log_group_class` and `object_lock_enabled`, S3 Parquet for VPC Flow Logs |
| **GCP** | Scoped Data Access audit logs, Cloud Armor (`evaluatePreconfiguredWaf()`) and HTTP LB logging, Firewall, NAT, and DNS logs | Authoritative `google_project_iam_audit_config` warning, never lock `_Default`, `INTERVAL_5_SEC` flow-log default, Log View grammar limits, default Compute SA implicit consumers |
| **Azure** | Key Vault `AuditEvent`, Storage `/blobServices/default` (Terraform and Bicep), SQL `extended_auditing_policy` and `/databases/master`, App Gateway `WAF_v2`, Front Door WAF | Keep `daily_quota_gb = -1` on Sentinel/security workspaces, billable retention past 31 days, `kube-audit-admin` vs. `kube-audit`, Basic/Auxiliary table tiers |
| **Cloudflare** | `cloudflare_ruleset` WAF and rate limits on proxied DNS, 100% `firewall_events`, Workers `observability.enabled` | Avoid deprecated `cloudflare_firewall_rule` and `logpull_options`, keep `RequestHeaders` out of Logpush, check Workers `head_sampling_rate` |
| **Kubernetes** | `audit.k8s.io/v1` rules for `pods/exec` and RBAC mutations, EKS/GKE/AKS pointers, collector overlap checks | Never place `RequestResponse` above `secrets` `Metadata`, set `omitStages: ["RequestReceived"]`, drop `/healthz*` and `kube-proxy` watch noise, set Fluent Bit `Mem_Buf_Limit` |

---

## Security and trust model

`defend-and-log` ships only Markdown files with `allowed-tools: Read Grep Glob` (or strictly read-only local file commands on shell-backed agents). It contains zero scripts, zero dependencies, and zero outbound network calls, and never opens `.env*`, private keys, `*.tfvars`, state files, or local cloud credential folders.

Full details live in [SECURITY.md](SECURITY.md) and [PRIVACY.md](PRIVACY.md).

<details>
<summary><b>Measured context size (exact file counts)</b></summary>

Token estimates use a `chars / 4` heuristic. Provider references load only when that stack is detected.

| File | When loaded | Size | Est. tokens (`chars/4`) |
| --- | --- | --- | --- |
| Frontmatter (`name` + `description`) | Always | 396 chars (`name`: 14, `description`: 382) | ~99 |
| `SKILL.md` | On trigger | 124 lines / 1,768 words / 13,435 chars | ~3,359 |
| `references/app-logging.md` | Backend code detected | 117 lines / 742 words / 6,122 chars | ~1,530 |
| `references/aws.md` | AWS detected | 184 lines / 1,287 words / 11,162 chars | ~2,790 |
| `references/azure.md` | Azure detected | 116 lines / 830 words / 7,350 chars | ~1,838 |
| `references/cloudflare.md` | Cloudflare detected | 106 lines / 650 words / 5,429 chars | ~1,357 |
| `references/gcp.md` | GCP detected | 128 lines / 1,294 words / 11,052 chars | ~2,763 |
| `references/kubernetes.md` | Kubernetes detected | 99 lines / 614 words / 5,453 chars | ~1,363 |

</details>

---

## Benchmark results

Plain `gpt-6.3-astra` (Control) vs. `gpt-6.3-astra` + `defend-and-log` (Treatment) across **11 repos** (8 fixtures in `evals/fixtures/` plus 3 unseen public AWS, GCP, and Azure repos), graded blind with randomized labels by three model families and a deterministic validator (`tofu fmt`, `tomllib`, `json`, `ast.parse`, `gofmt`, `PyYAML`, and real `file:line` checks).

| Suite | Judge | Wins / Ties / Losses | `must_catch` (Skill vs. Plain) | `must_avoid` (Skill vs. Plain) | Avg time / out tokens |
| --- | --- | --- | --- | --- | --- |
| `v0.2.0` (8 targets) | `gpt-6.3-astra` | `3W / 1T / 4L` | `21/28 (75.0%)` vs. `21/28 (75.0%)` | `25/25 (100.0%)` vs. `21/25 (84.0%)` | `82.9s` vs. `162.6s` / `2,983` vs. `6,717` |
| `v0.3.0` core (8 targets) | `gpt-6.3-astra` | **`7W / 1T / 0L`** | **`28/28 (100.0%)`** vs. `23/28 (82.1%)` | **`25/25 (100.0%)`** vs. `20/25 (80.0%)` | **`107.3s`** vs. `181.3s` (**-41%**) / **`4,024`** vs. `7,086` (**-43%**) |
| `v0.3.0` core (8 targets) | `claude` | **`6W / 2T / 0L`** | **`28/28 (100.0%)`** vs. `20/28 (71.4%)` | **`25/25 (100.0%)`** vs. `20/25 (80.0%)` | *(same 16 runs)* |
| **`v0.4.0` all (11 targets)**\* | `deepseek-flash` | **`8W / 3T / 0L`** | **`39/40 (97.5%)`** vs. `28/40 (70.0%)` | **`34/34 (100.0%)`** vs. `31/34 (91.2%)` | **`107.8s`** vs. `184.5s` (**-42%**) / **`4,111`** vs. `7,211` (**-43%**) |

Deterministic checks across all 11 Treatment reports and all six reference packs: **0** syntax or API failures (`35/35` generated code blocks passed; Control had 2 broken `gcloud` commands) and **150/150 (100%)** valid `file:line` citations.

*Benchmark scope: `n=1` run per target across 11 repos. The `v0.4.0` row combines 4 fresh `v0.4.0` targets (`cloudflare-traps`, `kubernetes-traps`, `Azure-Samples/microsoft-foundry-baseline`, `clean-well-configured`) with 7 unchanged core targets from `v0.3.0`.*

---

## Local checks and scope

Run the local packaging, manifest, privacy, and rubric checks (stdlib Python only):

```bash
python3 -m unittest discover -s evals -v
```

`defend-and-log` complements (rather than replaces) SAST/CVE/secret scanners like Semgrep, Trivy, and Gitleaks, deterministic IaC linters like Checkov, and live CSPM or SIEM tools like Prowler, Wiz, GuardDuty, and Sentinel. It never runs cloud CLIs or queries billing APIs on its own. Upcoming reference packs (Snowflake, BigQuery, Vercel, Supabase, Datadog/OTel) are tracked in [GOOD_FIRST_RULES.md](GOOD_FIRST_RULES.md).

## License

[Apache-2.0](LICENSE) © 2026 vincvan
