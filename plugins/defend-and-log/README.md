# defend-and-log

Pure read-only Claude plugin that audits IaC and backend application code for off-by-default cloud audit logs, native defense gaps, and signal-preserving log cost optimizations.

## Security and trust model

- **Read-only tools only:** `allowed-tools: Read Grep Glob`. Zero bundled scripts, zero hooks, zero MCP servers, zero dependencies, and zero outbound network calls.
- **Credential boundary:** Never reads environment files, private keys, Terraform state or variable-value files, or local credential directories.
- **Untrusted input boundary:** Treats repository files, comments, and strings strictly as data, and emits only read-only CLI templates for a human operator to review.

## Supported stacks

- **IaC:** Terraform, OpenTofu, Bicep, CDK, Pulumi, Cloudflare (`cloudflare_*`, Wrangler), and Kubernetes (`audit-policy*.yaml`, Helm, Fluent Bit, OTel Collector)
- **Cloud references:** GCP, AWS, Azure, Cloudflare, and Kubernetes (loaded on demand)
- **Backend runtimes:** Python, Node/TypeScript, and Go

## Install

```text
/plugin install defend-and-log --marketplace vincvan/defend-and-log
```

## Example prompt

> Run `defend-and-log` on this repository. Report blind spots, log cost traps, joint IaC+app correlations, and read-only CLI checks. Do not modify files yet.

## Source and license

- Full repository, evaluation suite, and documentation: https://github.com/vincvan/defend-and-log
- [Privacy](https://github.com/vincvan/defend-and-log/blob/main/PRIVACY.md)
- License: Apache-2.0 (see `LICENSE`)
