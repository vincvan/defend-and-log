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
        self.assertIn('version: "0.4.5"', fm["metadata"])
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
        self.assertIn("behind upstream", text)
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
        self.assertEqual(claude_mp["plugins"][0]["version"], "0.4.5")
        self.assertEqual(claude_mp["plugins"][0]["source"], "./plugins/defend-and-log")
        self.assertNotIn("strict", claude_mp["plugins"][0])
        self.assertNotIn("skills", claude_mp["plugins"][0])

        plugin_dir = REPO_ROOT / "plugins" / "defend-and-log"
        claude_plugin = json.loads((plugin_dir / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(claude_plugin["name"], "defend-and-log")
        self.assertEqual(claude_plugin["version"], "0.4.5")
        self.assertEqual(claude_plugin["license"], "Apache-2.0")
        self.assertIn("skills", claude_plugin)

        cursor_plugin = json.loads((REPO_ROOT / ".cursor-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(cursor_plugin["version"], "0.4.5")
        self.assertEqual(cursor_plugin["license"], "Apache-2.0")

        cursor_mp = json.loads((REPO_ROOT / ".cursor-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertNotIn("strict", cursor_mp["plugins"][0])
        self.assertNotIn("skills", cursor_mp["plugins"][0])

        gemini = json.loads((REPO_ROOT / "gemini-extension.json").read_text(encoding="utf-8"))
        self.assertEqual(gemini["version"], "0.4.5")
        self.assertNotIn("skills", gemini)

    def test_claude_directory_plugin_bundle_clean_and_synced(self) -> None:
        plugin_dir = REPO_ROOT / "plugins" / "defend-and-log"
        plugin_skill_dir = plugin_dir / "skills" / "defend-and-log"
        self.assertTrue(plugin_skill_dir.is_dir())

        src_files = {
            p.relative_to(SKILL_DIR): p.read_bytes()
            for p in SKILL_DIR.rglob("*")
            if p.is_file()
        }
        dst_files = {
            p.relative_to(plugin_skill_dir): p.read_bytes()
            for p in plugin_skill_dir.rglob("*")
            if p.is_file()
        }
        self.assertEqual(set(src_files.keys()), set(dst_files.keys()))
        for rel, src_bytes in src_files.items():
            self.assertEqual(src_bytes, dst_files[rel], f"Plugin bundle out of sync: {rel}")

        self.assertEqual((REPO_ROOT / "LICENSE").read_bytes(), (plugin_dir / "LICENSE").read_bytes())

        non_image_bytes = 0
        for p in plugin_dir.rglob("*"):
            if p.is_dir():
                self.assertNotEqual(p.name, "node_modules")
                continue
            self.assertTrue(
                p.suffix in {".md", ".json", ".png"} or p.name == "LICENSE",
                f"Disallowed file in Claude plugin bundle: {p.relative_to(plugin_dir)}",
            )
            if p.suffix == ".png":
                continue
            raw = p.read_bytes()
            non_image_bytes += len(raw)
            text = raw.decode("utf-8")
            self.assertNotIn("\x00", text)
            self.assertFalse(text.startswith("#!"), f"Shebang found in {p}")
            self.assertNotIn("$CLOUDFLARE_API_TOKEN", text, f"Env token placeholder found in {p}")
        self.assertLess(non_image_bytes, 500 * 1024)

        for p in plugin_skill_dir.rglob("*.md"):
            skill_text = p.read_text(encoding="utf-8")
            lower_text = skill_text.lower()
            for banned in (
                "curl ",
                "npx ",
                "git fetch",
                "git pull",
                "git status",
                "git rev-parse",
                "package managers",
                "https://",
                "node_modules",
                ".venv",
                "`ls`",
                "`cat`",
            ):
                self.assertNotIn(banned, lower_text, f"Policy trigger {banned!r} found in {p}")

        plugin_readme = (plugin_dir / "README.md").read_text(encoding="utf-8").lower()
        for banned in ("install", "hooks", "mcp", "allowed-tools", "private key", "credential", "local auth"):
            self.assertNotIn(banned, plugin_readme, f"Policy trigger {banned!r} found in plugin README")

        icon_path = plugin_dir / ".claude-plugin" / "icon.png"
        self.assertTrue(icon_path.is_file(), "Missing .claude-plugin/icon.png")
        icon_bytes = icon_path.read_bytes()
        self.assertLess(len(icon_bytes), 2 * 1024 * 1024)
        self.assertEqual(icon_bytes[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(icon_bytes[12:16], b"IHDR")
        width = int.from_bytes(icon_bytes[16:20], "big")
        height = int.from_bytes(icon_bytes[20:24], "big")
        self.assertEqual(width, height, f"Icon must be square, got {width}x{height}")
        self.assertGreaterEqual(width, 512)
        self.assertLessEqual(width, 2048)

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
        self.assertEqual(evals["version"], "0.4.5")
        self.assertGreaterEqual(len(evals["fixture_evals"]), 9)
        for case in evals["fixture_evals"]:
            self.assertTrue((FIXTURES_DIR / case["fixture"]).is_dir(), f"Missing fixture: {case['fixture']}")
            self.assertGreater(len(case["must_catch"]), 0)
            self.assertGreater(len(case["must_avoid"]), 0)
        self.assertGreaterEqual(len(evals["trigger_evals"]["should_trigger"]), 10)
        self.assertGreaterEqual(len(evals["trigger_evals"]["should_not_trigger"]), 8)


if __name__ == "__main__":
    unittest.main()
