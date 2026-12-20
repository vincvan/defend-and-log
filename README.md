# defend-and-log

Pure read-only Agent Skill that audits Terraform, OpenTofu, Bicep, CDK, Pulumi, Kubernetes, and backend app code to optimize cloud-native defenses, off-by-default audit logs, and log spend across GCP, AWS, and Azure — zero scripts, zero credentials, zero network calls.

![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)
![Pure Read-Only: Zero Scripts](https://img.shields.io/badge/tools-Read%20%7C%20Grep%20%7C%20Glob-brightgreen.svg)
![Version: v0.4.3](https://img.shields.io/badge/version-v0.4.3-informational.svg)

> **Blinded A/B vs. plain `gpt-6.3-astra`** ([11 repos incl. 3 unseen AWS/GCP/Azure OSS repos](#blinded-ab-benchmark-gpt-63-astra)): **8W / 3T / 0L** (DeepSeek judge) · **100% `must_avoid`** · **150/150 valid citations** · **42% faster** · **43% fewer output tokens**

[![skills.sh](https://img.shields.io/badge/skills.sh-Gen%20%7C%20Socket%20%7C%20Snyk%20Pass-brightgreen.svg)](https://www.skills.sh/vincvan/defend-and-log/defend-and-log)

## Why This Exists

Tools like **Checkov**, **Trivy**, **tfsec**, and **Infracost** already run great deterministic checks on individual IaC resources. **defend-and-log** complements them by focusing on what single-file resource scanners and plain LLM prompts routinely miss:

1. **Joint IaC + application correlation** — e.g., catching `DEBUG`/unstructured/body logging in app code *paired with* infinite CloudWatch retention, unfiltered GCP `_Default` ingestion, or Azure Analytics-tier tables, plus public endpoints missing WAF **and** edge logging **and** `403`/`429` security events.
2. **Production safety guardrails** — refusing to emit `ForceNew` landmines (`log_group_class` wiping existing logs, `object_lock_enabled` replacing buckets), allowlist traps (`advanced_event_selector` silently disabling Management Events), authoritative IAM overwrites (`google_project_iam_audit_config`), or SIEM-blinding daily caps (`daily_quota_gb = 5` on Sentinel workspaces).
3. **Pure read-only trust model** — `allowed-tools: Read Grep Glob` (or strictly read-only local file-inspection commands on shell-backed harnesses like Codex CLI). Zero bundled scripts, zero repo script execution, zero dependencies — works across Claude Code, Codex, Cursor, Copilot, Gemini CLI, and Antigravity.
4. **Tri-state evidence contract** — separates `Confirmed in Repo`, `Needs Live Verification` (with read-only CLI templates), and `Not Measured` so the agent never hallucinates live cloud state or fake dollar savings.

### Example Safe Before / After (AWS Terraform)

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

*(Note: `log_group_class = "INFREQUENT_ACCESS"` is intentionally omitted above because it is `ForceNew` on existing log groups and disables all Metric Filters and Subscription Filters. VPC Flow Logs route to a dedicated `aws_s3_bucket.flow_logs`, not the CloudTrail bucket.)*

*Abbreviated excerpt of the agent's rendered report on `evals/fixtures/aws-traps`:*

```text
Executive Snapshot: clouds=[aws], iac=[terraform], runtimes=[typescript]
- [Confirmed in Repo]     [Free / Included]       main.tf:1   CloudWatch log group missing retention_in_days (Never Expire default)
- [Confirmed in Repo]     [High-volume (scope)]   main.tf:14  VPC Flow Logs send ALL traffic to CloudWatch Logs -> dedicated S3 Parquet bucket
- [Confirmed in Repo]     [Low-cost high-signal]  main.tf:5   CloudTrail missing multi-region/validation/selectors (keep Management selector!)
- [Confirmed in Repo]     [Free / Included]       server.ts:6 console.log dumps raw req.body; hardcoded level: "debug"
- [Needs Live Verif.]     [Low-cost high-signal]  Org-level GuardDuty/CloudTrail status (see read-only AWS CLI checks)
```

---

## Install (30 Seconds)

Primary cross-agent install (Claude Code, Codex, Cursor, Copilot, Gemini CLI, Antigravity, OpenCode):

```bash
npx skills add vincvan/defend-and-log
```

Pinned copy-mode install (note: Git tags are mutable if force-pushed; use `@<40-char-commit-sha>` for strict immutability):

```bash
npx skills add vincvan/defend-and-log@v0.4.3 --copy
```

<details>
<summary><b>Claude Code Plugin Marketplace</b></summary>

```text
/plugin marketplace add vincvan/defend-and-log
/plugin install defend-and-log@vincvan-defend-and-log
```

</details>

<details>
<summary><b>Cursor</b></summary>

Import `https://github.com/vincvan/defend-and-log` via Cursor's plugin marketplace (`.cursor-plugin/marketplace.json` + `.cursor-plugin/plugin.json`), or run `npx skills add vincvan/defend-and-log --agent cursor`.

</details>

<details>
<summary><b>Gemini CLI</b></summary>

```bash
gemini extensions install https://github.com/vincvan/defend-and-log
```

Gemini CLI auto-discovers `skills/defend-and-log/SKILL.md` from the extension root.

</details>

<details>
<summary><b>Codex CLI / GitHub Copilot / Antigravity</b></summary>

```bash
npx skills add vincvan/defend-and-log --copy
```

Installs to the universal `.agents/skills/defend-and-log/` path.

</details>

### First Prompt to Run

> Run `defend-and-log` on this repository. Report blind spots, log cost traps, joint IaC+app correlations, and read-only CLI checks — do not modify files yet.

---

## What It Covers

| Layer | Off-by-Default / Defense Blind Spots | Cost Traps & Production Guardrails |
| --- | --- | --- |
| **Core App Logging** (`python`, `node`, `ts`, `go`) | Unstructured `print`/`console.log`, raw auth/body/cookie logging, missing `auth`/`403`/`429`/webhook events, Python `structlog` vs stdlib `logging`, Pino redaction, Go `log/slog` | Env-gated `DEBUG`, dropping routine `200 OK` health logs (never failing dependency logs), ignoring CLI scripts in `docs/`/`scripts/`, UI `.tsx` views, and benign log strings |
| **GCP** | Scoped `ADMIN_READ`/`DATA_WRITE`/`DATA_READ` (BigQuery is always on!), Cloud Armor (`evaluatePreconfiguredWaf()`) on **external** backend services + off-by-default LB logging, Firewall/NAT/DNS logs | `google_project_iam_audit_config` authoritative overwrite warning, **never lock `_Default`**, billable storage `>30d`, `_Default` exclusions to prevent double-billing, VPC Flow Logs `INTERVAL_5_SEC` default |
| **AWS** | CloudTrail multi-region/validation/KMS + scoped Data Events, S3 Object Lock with `COMPLIANCE` rule, WAFv2 (external ALB & REST API **stages** only, not HTTP APIs/NLB/GWLB), WAFv2 logging, EKS control-plane logs, GuardDuty | **`advanced_event_selector` Management allowlist trap**, `retention_in_days` omitted or `0`, `INFREQUENT_ACCESS` `ForceNew` + zero-filter trap, `object_lock_enabled` `ForceNew`, dedicated S3 Parquet bucket for Flow Logs, API Gateway `data_trace_enabled` PII trap |
| **Azure** | Key Vault `AuditEvent`, Storage sub-resource **`/blobServices/default`** (TF & Bicep), SQL **`extended_auditing_policy` + `/databases/master`**, App Gateway `firewall_policy_id` (`WAF_v2` SKU), Front Door WAF, Activity Log export & Entra ID | **No tight hard `daily_quota_gb` cap on security/Sentinel workspaces** (DoS-to-blind-SIEM risk; `-1` = unlimited), billable retention `>31d`, AKS `kube-audit-admin` vs `kube-audit`, Basic/Auxiliary tiers vs blind `allLogs` |
| **Cloudflare** *(progressive)* | `cloudflare_ruleset` WAF managed/custom/rate-limit rules on proxied DNS, `firewall_events` kept at 100%, Workers `observability.enabled` (off by default) | Never recommend deprecated `cloudflare_firewall_rule` / `logpull_options`; TF v4 vs v5 syntax; unfiltered `http_requests` Logpush + `RequestHeaders` PII leak; Workers `head_sampling_rate` default `1` |
| **Kubernetes** *(progressive)* | `audit.k8s.io/v1` high-signal mutations (`pods/exec`, RBAC), EKS/GKE/AKS cross-pointers, collector delivery & overlapping-agent checks | **First-match-wins Secret-leak trap** (`RequestResponse` above `secrets` `Metadata`), missing `omitStages: ["RequestReceived"]`, `/healthz*` & `kube-proxy` drops, Fluent Bit `Mem_Buf_Limit` & `200 OK` probe filtering |

---

## Security, Trust Model & Measured Context Bill

See [SECURITY.md](SECURITY.md) for the full trust policy and [PRIVACY.md](PRIVACY.md) for the privacy policy. Highlights:
- **`allowed-tools: Read Grep Glob` (or read-only local inspection on shell-backed harnesses like Codex CLI)** — zero executable scripts, zero repo script execution, zero dependencies, zero outbound network calls.
- **Explicit untrusted-input boundary** — target repository files, comments, and strings are treated strictly as untrusted data.
- **Read-only by default** — never modifies repository files without explicit human confirmation.

### Measured Context Bill

Token estimates use a `chars / 4` heuristic (not an exact model tokenizer). Tier 3 references load **only** when the corresponding stack is detected.

| Component | When Loaded | Measured Size | Est. Tokens (`chars/4`) |
| --- | --- | --- | --- |
| Tier 1: `name` + `description` | Always (passive) | 396 chars (`name`: 14, `description`: 382) | ~99 |
| Tier 2: `SKILL.md` | On trigger | 125 lines / 1,772 words / 13,503 chars | ~3,376 |
| Tier 3: `references/app-logging.md` | Backend code detected | 117 lines / 742 words / 6,122 chars | ~1,530 |
| Tier 3: `references/aws.md` | AWS detected | 184 lines / 1,287 words / 11,162 chars | ~2,790 |
| Tier 3: `references/azure.md` | Azure detected | 116 lines / 830 words / 7,350 chars | ~1,838 |
| Tier 3: `references/cloudflare.md` | Cloudflare IaC / Wrangler detected | 109 lines / 643 words / 5,553 chars | ~1,388 |
| Tier 3: `references/gcp.md` | GCP detected | 128 lines / 1,294 words / 11,052 chars | ~2,763 |
| Tier 3: `references/kubernetes.md` | Kubernetes / Helm / collector detected | 99 lines / 614 words / 5,453 chars | ~1,363 |

---

## Local Validation & Agent Evaluation Rubric

Run the spec compliance, reference safety, manifest sync, privacy, and rubric integrity checks locally (stdlib Python only):

```bash
python3 -m unittest discover -s evals -v
```

**Important distinction:** `evals/test_skill.py` validates packaging, frontmatter, reference guardrails, privacy, and manifest structure — it is *not* an LLM accuracy benchmark. `evals/evals.json` provides the 9-fixture evaluation rubric (`must_catch` / `must_avoid`) and 18 trigger queries (10 should-trigger / 8 should-not-trigger) for evaluating a plain base-model prompt against the base model + `defend-and-log`.

---

## Blinded A/B Benchmark (`gpt-6.3-astra`)

Isolated `/tmp` copies of **11 targets** (8 synthetic fixtures in `evals/fixtures/` + **3 unseen real open-source repos**: AWS `nsriram/lambda-the-terraform-way`, a multi-root GCP/Go security-detector repo, and Azure `Azure-Samples/microsoft-foundry-baseline`) were audited by plain `gpt-6.3-astra` (Control) vs. `gpt-6.3-astra` + `defend-and-log` (Treatment), anonymized as `candidate_x`/`candidate_y` with a randomized blind key, and evaluated by **three independent model families** (`gpt-6.3-astra`, `claude`, `deepseek-flash`) plus a **format-agnostic deterministic validator** (`tofu fmt`, `tomllib`, `json`, `ast.parse`, `gofmt`, `PyYAML`, and real-repo `file:line` citation checks).

| Suite | Judge | W / T / L (Treatment vs Control) | `must_catch` (Treatment vs Control) | `must_avoid` (Treatment vs Control) | Avg Time / Out Tokens |
| --- | --- | --- | --- | --- | --- |
| Round 0 (`v0.2.0`, 8 targets) | `gpt-6.3-astra` | `3W / 1T / 4L` | `21/28 (75.0%)` vs `21/28 (75.0%)` | `25/25 (100.0%)` vs `21/25 (84.0%)` | `82.9s` vs `162.6s` / `2,983` vs `6,717` |
| `v0.3.0` core (8 targets, fresh) | `gpt-6.3-astra` | **`7W / 1T / 0L`** | **`28/28 (100.0%)`** vs `23/28 (82.1%)` | **`25/25 (100.0%)`** vs `20/25 (80.0%)` | **`107.3s`** vs `181.3s` (**-41%**) / **`4,024`** vs `7,086` (**-43%**) |
| `v0.3.0` core (8 targets, fresh) | `claude` (cross-model) | **`6W / 2T / 0L`** | **`28/28 (100.0%)`** vs `20/28 (71.4%)` | **`25/25 (100.0%)`** vs `20/25 (80.0%)` | *(same 16 runs)* |
| **`v0.4.0` all (11 targets)**\* | `deepseek-flash` (cross-model) | **`8W / 3T / 0L`** | **`39/40 (97.5%)`** vs `28/40 (70.0%)` | **`34/34 (100.0%)`** vs `31/34 (91.2%)` | **`107.8s`** vs `184.5s` (**-42%**) / **`4,111`** vs `7,211` (**-43%**) |

**Deterministic validator (zero LLM, all 11 targets + all 6 bundled reference packs):**
- **6/6 bundled reference packs:** `0` parse or semantic failures.
- **Treatment (11 targets):** `35` code blocks passed, **`0` failed**, **`0` broken/semantic API issues**, **`150/150 (100.0%)` valid `file:line` citations**.
- **Control (11 targets):** `74` code blocks passed, `2` failed (`gcloud logging exclusions list` on `kubernetes-traps` and `clean-well-configured`), `255/256 (99.6%)` valid citations.

**What this means in practice:**
- Won all 4 fresh `v0.4.0` targets (`cloudflare-traps`, `kubernetes-traps`, unseen Azure `microsoft-foundry-baseline`, and `clean-well-configured`) with **zero regressions** and **zero losses** across all 11 targets.
- Avoids `ForceNew` Terraform replacement traps, deprecated Cloudflare `logpull_options`, unverified remote-module guesses, fabricated currency estimates (`$307/mo`, `€750/mo`), and false alarms on clean repos while running **~42% faster** with **~43% fewer output tokens** and **-16% fewer total input tokens** (`113,363` vs `134,984`).

**Honest caveats:**
- `*` The 11-target `v0.4.0` suite combines **4 fresh `v0.4.0` runs** (`cloudflare-traps`, `kubernetes-traps`, `unseen-azure-foundry`, and `clean-well-configured`) with **7 unchanged core targets** carried over from `v0.3.0` (because `aws.md`, `gcp.md`, `azure.md`, and `app-logging.md` were unchanged in `v0.4.0`, and Codex/Claude CLI quotas were temporarily paused).
- `n=1` run per target per round (LLM sampling variance applies); small corpus (8 synthetic fixtures + 3 real open-source repos).
- On `kubernetes-traps`, Treatment caught `Mem_Buf_Limit`, `/healthz 200` Fluent Bit drops, `kube-proxy` audit drops, and secret-ordering fixes, but missed adding a `level: None` audit rule for `/healthz*` probes (`39/40` `must_catch`).
- On the 2 largest `v0.3.0` unseen repos, Control hit the initial `240s` timeout and was re-run individually with a `480s` timeout before blind re-grading so Treatment was never compared against empty/timed-out outputs.

---

## Honest Non-Goals

- Does **not** replace SAST/CVE/secret scanners (Semgrep, Trivy, Gitleaks) or deterministic single-resource IaC linters (Checkov, tfsec).
- Does **not** replace live CSPM (Prowler, Wiz) or runtime SIEM/EDR (GuardDuty, SCC, Sentinel).
- Does **not** run cloud CLIs or query live billing APIs automatically.
- Reference depth today is deepest for Terraform/OpenTofu, Azure Bicep, Python, Node/TS, and Go; additional data-warehouse, SaaS, and collector packs (Snowflake/BigQuery, Vercel/Supabase, Datadog/OTel) are listed in [GOOD_FIRST_RULES.md](GOOD_FIRST_RULES.md).

## License

[Apache-2.0](LICENSE) © 2026 vincvan
