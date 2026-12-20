"""Stdlib unittest suite validating SKILL.md compliance, references, manifests, privacy, and eval rubric."""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = REPO_ROOT / "skills" / "defend-and-log"
SKILL_MD = SKILL_DIR / "SKILL.md"
REFERENCES_DIR = SKILL_DIR / "references"
FIXTURES_DIR = REPO_ROOT / "evals" / "fixtures"
EVALS_JSON = REPO_ROOT / "evals" / "evals.json"

ALLOWED_FRONTMATTER_KEYS = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
}
REQUIRED_FRONTMATTER_KEYS = {"name", "description"}


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Minimal YAML frontmatter parser checking top-level keys without third-party deps."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise AssertionError("SKILL.md missing opening YAML frontmatter delimiter '---'")
    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        raise AssertionError("SKILL.md missing closing YAML frontmatter delimiter '---'")

    fm: dict[str, str] = {}
    current_key: str | None = None
    for line in lines[1:end_idx]:
        if not line.strip():
            continue
        if line.startswith((" ", "\t")):
            if current_key is not None:
                fm[current_key] = (fm[current_key] + " " + line.strip()).strip()
            continue
        if ":" not in line:
            raise AssertionError(f"Malformed frontmatter line: {line!r}")
        key, val = line.split(":", 1)
        current_key = key.strip()
        val_stripped = val.strip()
        if val_stripped in {">-", "|", ">", "|-"}:
            val_stripped = ""
        fm[current_key] = val_stripped

    return fm, "\n".join(lines[end_idx + 1 :])


class TestSkillSpecAndTrust(unittest.TestCase):
    def test_frontmatter_and_budgets(self) -> None:
        text = SKILL_MD.read_text(encoding="utf-8")
        fm, _body = parse_frontmatter(text)

        keys = set(fm.keys())
        self.assertTrue(REQUIRED_FRONTMATTER_KEYS.issubset(keys))
        self.assertTrue(keys.issubset(ALLOWED_FRONTMATTER_KEYS))
        self.assertEqual(fm["name"], SKILL_DIR.name)
        self.assertRegex(fm["name"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertLessEqual(len(fm["description"]), 450)
        self.assertGreater(len(fm["description"]), 40)
        self.assertEqual(fm["license"], "Apache-2.0")
        self.assertIn('version: "0.4.2"', fm["metadata"])
        self.assertEqual(fm["allowed-tools"], "Read Grep Glob")

        line_count = len(text.splitlines())
        self.assertLess(line_count, 220, f"SKILL.md too long: {line_count} lines")

    def test_pure_read_only_no_scripts_or_unsafe_patterns(self) -> None:
        self.assertFalse((SKILL_DIR / "scripts").exists(), "scripts/ must not exist in pure read-only skill")
        text = SKILL_MD.read_text(encoding="utf-8")
        self.assertNotIn("Bash(", text)
        self.assertNotRegex(text, r"curl\s+.*\|\s*(?:sh|bash)")
        self.assertNotIn("wget ", text.lower())
        self.assertNotIn("eval(", text)
        self.assertNotIn("<!--", text)
        self.assertNotIn("~/.aws", text)
        self.assertNotIn("~/.kube", text)
        self.assertIn("git status -sb", text)
        self.assertIn("out-of-band", text)
        self.assertIn("implicit consumers", text)


class TestCloudReferences(unittest.TestCase):
    def test_all_references_exist_and_contain_critical_safety_rules(self) -> None:
        text = SKILL_MD.read_text(encoding="utf-8")
        refs = set(re.findall(r"references/[a-z0-9-]+\.md", text))
        self.assertEqual(
            refs,
            {
                "references/app-logging.md",
                "references/gcp.md",
                "references/aws.md",
                "references/azure.md",
                "references/cloudflare.md",
                "references/kubernetes.md",
            },
        )
        for ref in refs:
            self.assertTrue((SKILL_DIR / ref).is_file(), f"Missing {ref}")

        aws = (REFERENCES_DIR / "aws.md").read_text(encoding="utf-8")
        self.assertIn("ForceNew", aws)
        self.assertIn('equals = ["Management"]', aws)
        self.assertIn('mode = "COMPLIANCE"', aws)
        self.assertIn("aws_api_gateway_stage", aws)
        self.assertIn("list-resources-for-web-acl", aws)

        gcp = (REFERENCES_DIR / "gcp.md").read_text(encoding="utf-8")
        self.assertIn("evaluatePreconfiguredWaf", gcp)
        self.assertNotIn("evaluatePreconfiguredExpr('sqli", gcp)
        self.assertIn("authoritative", gcp.lower())
        self.assertIn("never recommend `locked = true` on `_default`", gcp.lower())
        self.assertIn("INTERVAL_5_SEC", gcp)
        self.assertNotIn("exclusions list", gcp)
        self.assertIn("build_config.service_account", gcp)
        self.assertIn("google_logging_log_view", gcp)

        azure = (REFERENCES_DIR / "azure.md").read_text(encoding="utf-8")
        self.assertIn("blobServices/default", azure)
        self.assertIn("databases/master", azure)
        self.assertIn("firewall_policy_id", azure)
        self.assertIn("WAF_v2", azure)
        self.assertIn("daily_quota_gb      = -1", azure)
        self.assertIn("kube-audit-admin", azure)

        app = (REFERENCES_DIR / "app-logging.md").read_text(encoding="utf-8")
        self.assertIn("log/slog", app)
        self.assertIn("extra={", app)
        self.assertIn("reason_code", app)
        self.assertIn("token_hash", app)

        cf = (REFERENCES_DIR / "cloudflare.md").read_text(encoding="utf-8")
        self.assertIn("cloudflare_ruleset", cf)
        self.assertIn("output_options", cf)
        self.assertIn("head_sampling_rate", cf)
        self.assertIn("RequestHeaders", cf)

        k8s = (REFERENCES_DIR / "kubernetes.md").read_text(encoding="utf-8")
        self.assertIn("omitStages", k8s)
        self.assertIn("RequestReceived", k8s)
        self.assertIn("level: Metadata", k8s)
        self.assertIn("Mem_Buf_Limit", k8s)


class TestManifestsPrivacyAndRubric(unittest.TestCase):
    def test_manifests_valid_and_synced(self) -> None:
        claude_mp = json.loads((REPO_ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertIn("$schema", claude_mp)
        self.assertEqual(claude_mp["plugins"][0]["version"], "0.4.2")
        self.assertEqual(claude_mp["plugins"][0]["source"], "./")
        self.assertFalse(claude_mp["plugins"][0]["strict"])
        for rel in claude_mp["plugins"][0]["skills"]:
            self.assertTrue((REPO_ROOT / rel / "SKILL.md").is_file())

        cursor_plugin = json.loads((REPO_ROOT / ".cursor-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(cursor_plugin["version"], "0.4.2")
        self.assertEqual(cursor_plugin["license"], "Apache-2.0")

        cursor_mp = json.loads((REPO_ROOT / ".cursor-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertNotIn("strict", cursor_mp["plugins"][0])
        self.assertNotIn("skills", cursor_mp["plugins"][0])

        gemini = json.loads((REPO_ROOT / "gemini-extension.json").read_text(encoding="utf-8"))
        self.assertEqual(gemini["version"], "0.4.2")
        self.assertNotIn("skills", gemini)

    def test_no_personal_email_or_env_files(self) -> None:
        consumer_email_re = re.compile(
            r"[a-z0-9._%+-]+@(?:hotmail|gmail|outlook|live|yahoo|icloud)\.[a-z]{2,}",
            re.IGNORECASE,
        )
        for root, dirs, files in os.walk(REPO_ROOT):
            dirs[:] = [d for d in dirs if d not in {".git", "__pycache__"}]
            for fname in files:
                self.assertFalse(fname == ".env" or fname.startswith(".env."), f"Committed env file: {fname}")
                fpath = Path(root) / fname
                if fpath.resolve() == Path(__file__).resolve():
                    continue
                content = fpath.read_text(encoding="utf-8", errors="ignore")
                self.assertIsNone(consumer_email_re.search(content), f"Personal email leaked in {fpath}")
                self.assertNotIn("/Users/", content, f"Local workstation path leaked in {fpath}")
                self.assertNotIn("/home/", content, f"Local workstation path leaked in {fpath}")

    def test_eval_rubric_integrity(self) -> None:
        evals = json.loads(EVALS_JSON.read_text(encoding="utf-8"))
        self.assertEqual(evals["version"], "0.4.2")
        self.assertGreaterEqual(len(evals["fixture_evals"]), 9)
        for case in evals["fixture_evals"]:
            self.assertTrue((FIXTURES_DIR / case["fixture"]).is_dir(), f"Missing fixture: {case['fixture']}")
            self.assertGreater(len(case["must_catch"]), 0)
            self.assertGreater(len(case["must_avoid"]), 0)
        self.assertGreaterEqual(len(evals["trigger_evals"]["should_trigger"]), 10)
        self.assertGreaterEqual(len(evals["trigger_evals"]["should_not_trigger"]), 8)


if __name__ == "__main__":
    unittest.main()
