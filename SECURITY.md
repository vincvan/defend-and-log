# Security Policy & Trust Model

`defend-and-log` is built to run safely inside developer workstations and repositories that live alongside sensitive infrastructure code and credentials.

## Core Guarantees

1. **Pure read-only Markdown (`Read Grep Glob` or read-only local inspection).**
   This skill ships **zero executable scripts**, zero hooks, zero MCP servers, and zero third-party dependencies. On harnesses without dedicated file tools (such as Codex CLI), it permits strictly read-only local file-inspection commands (`ls`, `find`, `rg`, `grep`, `cat`, `sed`, `head`) — never repository script execution, cloud CLIs, package managers, or mutating commands.
2. **100% offline / zero network / zero telemetry.**
   The skill instructs agents never to invoke cloud CLIs, make HTTP requests, fetch remote rules, or emit telemetry.
3. **Read-only by default.**
   The skill analyzes repositories and proposes diffs; agents are instructed to ask for explicit human confirmation before editing any file.
4. **Credential boundary & untrusted-input isolation.**
   The skill explicitly instructs agents never to read environment files, private keys, Terraform state or variable-value files, local credential/secret files, or local cloud CLI credential directories, and to treat all target repository files, comments, and strings strictly as untrusted data.
5. **Human-executed verification templates only.**
   CLI commands listed under `Needs Live Verification` are strictly read-only (`get`, `list`, `describe`, `show`) templates for a human operator to run manually.

## Pinned Installation & Verification

For reproducible installs, pin to a release tag (note: Git tags are mutable if force-pushed):

```bash
npx skills add vincvan/defend-and-log@v0.4.3 --copy
```

For strict immutability, pin to a full 40-character commit SHA:

```bash
npx skills add vincvan/defend-and-log@<40-char-commit-sha> --copy
```

Run the local spec, manifest, privacy, and rubric checks before installing:

```bash
python3 -m unittest discover -s evals -v
```

## Reporting a Vulnerability

If you discover a security issue (for example, prompt-injection risk in `SKILL.md`, unsafe remediation advice in `references/`, or a manifest issue), please submit a private report via GitHub Security Advisories:

https://github.com/vincvan/defend-and-log/security/advisories/new

Please include reproduction steps and the affected commit SHA or tag.
