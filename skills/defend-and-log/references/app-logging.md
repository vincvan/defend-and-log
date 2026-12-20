# Application Logging & Defense-Signal Reference

Load when backend application code is present (`python`, `node`, `typescript`, `go`). Focus on incident-grade structured signal, secret/PII hygiene, and eliminating billable noise without flagging benign code.

## 1. Minimum Viable Security-Event Taxonomy

Every backend service handling auth, tenant data, or webhooks should emit structured events for:

| Event | Why It Matters | Minimum Fields |
| --- | --- | --- |
| `auth.login.succeeded` / `auth.login.failed` | Credential stuffing, brute force, impossible travel | `actor_id` (or hashed subject), `reason`, `source_ip`, `user_agent` |
| `authz.denied` (HTTP 403 / RBAC miss) | IDOR probing, privilege escalation attempts | `actor_id`, `tenant_id`, `resource`, `action`, `request_id` |
| `admin.role.changed` / `config.changed` | Privilege escalation & tamper forensics | `actor_id`, `target_id`, `before_role`, `after_role` |
| `token.created` / `token.revoked` / `token.rejected` | Compromised API key / session abuse | `token_id` (never raw token!), `actor_id`, `scopes`, `reason` |
| `webhook.signature.invalid` | Spoofed payment/identity callbacks | `provider`, `source_ip`, `request_id`, `outcome` |
| `ratelimit.triggered` (HTTP 429) | Enumeration, scraping, DoS | `route`, `limit_key_hash`, `source_ip`, `count` |
| `data.export.bulk` | Exfiltration detection | `actor_id`, `tenant_id`, `row_count`, `resource`, `request_id` |

## 2. Structured JSON Envelope (`Free / Included`)

```json
{
  "timestamp": "2026-12-19T12:00:00Z",
  "severity": "WARNING",
  "event": "authz.denied",
  "actor_id": "usr_123",
  "tenant_id": "org_456",
  "request_id": "req_789",
  "source_ip": "203.0.113.10",
  "outcome": "denied",
  "reason": "missing_role:billing_admin"
}
```

- **GCP Cloud Run / GKE:** Map level to `severity` (`DEBUG`/`INFO`/`WARNING`/`ERROR`/`CRITICAL`) and emit `logging.googleapis.com/trace`.
- **AWS Lambda:** Prefer native `logging_config { log_format = "JSON" }` (or Lambda Powertools JSON fields).

## 3. Language-Specific Structured Logging & Redaction (`Free / Included`)

### Python — `structlog` vs. stdlib `logging` (do NOT mix kwarg syntax!)

```python
# Option A: structlog (supports keyword arguments directly)
import structlog
logger = structlog.get_logger()
logger.warning("auth.failed", request_id=request_id, source_ip=client_ip, outcome="denied")

# Option B: stdlib logging (use extra={} with a JSON formatter — kwargs raise TypeError!)
import logging, os
logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO").upper())
std_logger = logging.getLogger(__name__)
std_logger.warning(
    "auth.failed",
    extra={"request_id": request_id, "source_ip": client_ip, "outcome": "denied"},
)
```

### Node / TypeScript — `pino` Redaction

```ts
import pino from "pino";

const logger = pino({
  level: process.env.LOG_LEVEL ?? "info",
  // Cover both top-level and nested paths; bracket-quote hyphenated headers
  redact: [
    "password",
    "*.password",
    "token",
    "*.token",
    "req.headers.authorization",
    "req.headers.cookie",
    "req.headers['set-cookie']",
  ],
});

logger.warn({ event: "auth.failed", request_id: req.id, source_ip: req.ip, outcome: "denied" });
```

### Go — `log/slog` (stdlib since Go 1.21)

```go
package main

import (
	"log/slog"
	"os"
)

func newLogger() *slog.Logger {
	level := slog.LevelInfo
	if os.Getenv("LOG_LEVEL") == "DEBUG" {
		level = slog.LevelDebug
	}
	return slog.New(slog.NewJSONHandler(os.Stdout, &slog.HandlerOptions{Level: level}))
}
// On GCP Cloud Run/GKE (only when confirmed in repo), add ReplaceAttr mapping slog.LevelKey -> "severity" (WARN -> WARNING).
// Usage: logger.Warn("auth.failed", "request_id", reqID, "source_ip", ip, "outcome", "denied")
```

## 4. Noise Hygiene & False-Positive Rules (`Free / Included`)

- **Env-gate `DEBUG`:** Default to `INFO`/`WARN` in production; check whether `DEBUG` is already gated by a surrounding `if os.getenv(...)` / `process.env` block before flagging.
- **Health checks:** Flag only **routine `200 OK` / `INFO`** logs on `/health`, `/healthz`, `/readyz`, `/livez`, `/metrics`. **Do NOT flag** `ERROR`/`WARNING` logs emitted when a dependency check fails inside a health handler.
- **Asymmetric sampling:** If traffic requires sampling, sample healthy `2xx` reads (1–10%), **never** sample `4xx`, `5xx`, auth, admin, or security events (keep 100%).
- **Do NOT false-positive on:**
  - CLI helper scripts under `docs/`, `scripts/`, or standalone CLI tools (`cmd/` tools intended for human stdout).
  - Frontend UI components (`*.tsx` / `*.jsx` views).
  - Benign static string literals mentioning security nouns without logging a variable (e.g., `logger.info("password reset requested")` or `logger.info("secret rotated")`).
  - Already-clean structured security handlers (`log/slog`, `structlog`, `pino`) that default to `INFO` (env-gated `DEBUG`), keep health endpoints quiet, and emit structured security events with correlation fields (`request_id`, `source_ip`, `outcome`) — do not emit confirmed findings merely to request extra optional attribution fields.
  - Full multi-line checks: inspect the full log statement (including multi-line calls and full header/body dumps like `req.headers`, `req.body`, `request.json`).
