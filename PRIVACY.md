# Privacy Policy

Effective date: 2026-12-20

`defend-and-log` is a pure read-only, offline Markdown Agent Skill licensed under Apache-2.0.

## Data Collection

- **No personal data collected.** `defend-and-log` does not collect, store, transmit, or sell personal information.
- **No telemetry or analytics.** The skill contains zero executable scripts, zero hooks, zero MCP servers, zero cookies, and zero tracking code.
- **No outbound network requests.** The skill runs strictly locally inside your AI coding agent and does not contact external servers or third-party services.

## Local File Access Boundary

The skill instructions restrict inspection to local infrastructure-as-code and backend application source files using read-only tools (`Read`, `Grep`, `Glob`), and explicitly instruct the agent **never** to read environment files, private keys, Terraform state or variable-value files, or local cloud credential directories.

Any data handled by your chosen AI model provider or coding agent platform is governed solely by that provider's own privacy policy.

## Security & Contact

For security concerns or privacy questions, see [SECURITY.md](SECURITY.md) or submit a private report via GitHub Security Advisories:

https://github.com/vincvan/defend-and-log/security/advisories/new
