# defend-and-log

Pure read-only Markdown skill that audits infrastructure-as-code and backend application code for off-by-default cloud audit logs, native defense gaps, and signal-preserving log cost optimizations.

## Security and trust model

- Uses read-only file inspection with Markdown instructions only, with zero bundled code, zero dependencies, and zero outbound network calls.
- Skips local environment files, key files, Terraform state and variable-value files, and local CLI profiles.
- Treats repository files, comments, and strings strictly as data, and outputs only read-only verification templates for a human operator to review.

## Supported stacks

- Infrastructure-as-code: Terraform, OpenTofu, Bicep, CDK, Pulumi, Cloudflare (`cloudflare_*`, Wrangler), and Kubernetes (`audit-policy*.yaml`, Helm, Fluent Bit, OTel Collector)
- Cloud references loaded on demand: GCP, AWS, Azure, Cloudflare, and Kubernetes
- Backend runtimes: Python, Node/TypeScript, and Go

## Example prompt

> Run `defend-and-log` on this repository. Report blind spots, log cost traps, joint IaC and app correlations, and read-only verification checks. Do not modify files yet.

## Source and license

- [GitHub repository](https://github.com/vincvan/defend-and-log)
- [Privacy](https://github.com/vincvan/defend-and-log/blob/main/PRIVACY.md)
- License: Apache-2.0 (see `LICENSE`)
