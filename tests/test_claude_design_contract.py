"""Contract of feature 006: the Claude version runs confined and publishes only valid output."""
import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch

from bs4 import BeautifulSoup

from website_downloader.claude_design import generate_claude_version
from web_management_fixtures import SITE_FOLDER, download, generated_design_system, snapshot, web_root

VALID = ("<!doctype html><html lang='pt-BR'><head><meta charset='utf-8'><link rel='stylesheet' href='tokens.css'></head><body>"
         "<section data-section='foundations'><h1>Versão do Claude</h1></section>"
         "<section data-section='components'><div role='tablist'><button type='button' role='tab' aria-controls='a' "
         "aria-selected='true'>Aba</button></div><div id='a' role='tabpanel'>Painel</div></section>"
         "<section data-section='example'><button type='button'>Ação</button></section></body></html>")


class FakeCli:
    executable = "claude-fake"

    def __init__(self):
        self.calls = []
        self.outcome = "valid"

    def status(self):
        return {"available": True, "reason": None, "version": "2.1.346"}

    def run(self, command, *, cwd, prompt, env, timeout, cancel, on_event):
        cwd = Path(cwd)
        self.calls.append({"command": list(command), "cwd": cwd, "env": dict(env), "prompt": prompt,
                           "inputs": {p.relative_to(cwd).as_posix() for p in (cwd / "input").rglob("*") if p.is_file()}})
        output = cwd / "output"
        output.mkdir(exist_ok=True)
        extra = {"remote": "<img src='https://evil.example/x.png' alt=''>", "script": "<script>1</script>",
                 "handler": "<button type='button' onclick='1'>x</button>"}
        html = VALID.replace("</body>", extra.get(self.outcome, "") + "</body>")
        if self.outcome == "incomplete":
            html = VALID.replace("data-section='example'", "data-section='other'")
        (output / "design-system.html").write_text(html, encoding="utf-8")
        (output / "tokens.css").write_text(":root{--color-accent:#0a7}", encoding="utf-8")
        (output / "changes.md").write_text("Nova hierarquia tipográfica.", encoding="utf-8")
        failed = self.outcome == "failed"
        return {"type": "result", "subtype": "error_during_execution" if failed else "success",
                "is_error": failed, "result": "limite de uso" if failed else "pronto"}


def unreachable_site(url, out_dir, timeout):
    return {"status": "unavailable", "reason": "offline"}


class ClaudeDesignContract(unittest.TestCase):
    def test_claude_runs_confined_and_only_valid_output_replaces_the_version(self):
        # US4/AC3, AC5-7, FR-011..FR-014, FR-016
        root, client = web_root(self)
        capture = download(self, client)
        generated_design_system(root, capture["capture_id"])
        catalog = root / "design-system" / "original" / "example.com"
        site = root / "sites" / SITE_FOLDER
        untouched = snapshot(catalog), snapshot(site)
        cli = FakeCli()

        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "segredo", "ANTHROPIC_AUTH_TOKEN": "segredo"}):
            result = generate_claude_version(root, "g-example.com", cli=cli, live=unreachable_site)
        self.assertEqual(result["status"], "complete", result)

        call = cli.calls[0]
        command = call["command"]
        self.assertEqual(command[0], "claude-fake")
        for flag in ("--restricted", "--safe-mode", "--strict-mcp-config", "--no-session-persistence"):
            self.assertIn(flag, command)
        self.assertEqual(command[command.index("--permission-mode") + 1], "dontAsk")
        for option in ("--tools", "--allowedTools"):
            self.assertEqual(set(command[command.index(option) + 1].split(",")), {"Read", "Write", "Edit", "Glob", "Grep"})
        joined = " ".join(command)
        for forbidden in ("dangerously", "bypassPermissions", "--add-dir"):
            self.assertNotIn(forbidden, joined)
        self.assertNotIn("ANTHROPIC_API_KEY", call["env"])
        self.assertNotIn("ANTHROPIC_AUTH_TOKEN", call["env"])
        self.assertTrue(call["cwd"].resolve().is_relative_to(root / ".cache"))
        self.assertIn("input/catalog/design-system.html", call["inputs"])

        published = root / "design-system" / "claude" / "g-example.com"
        metadata = json.loads((published / "claude.json").read_text(encoding="utf-8"))
        self.assertEqual(metadata["capture_id"], capture["capture_id"])
        self.assertEqual(metadata["live_reference"]["status"], "unavailable")
        self.assertIn("Versão do Claude", (published / "design-system.html").read_text(encoding="utf-8"))
        self.assertEqual((snapshot(catalog), snapshot(site)), untouched)
        # Interactions come from one authored script, added by the app and allowed by hash.
        scripts = BeautifulSoup((published / "design-system.html").read_text(encoding="utf-8"), "html.parser").find_all("script")
        self.assertEqual([tag.has_attr("data-ds-runtime") and not tag.has_attr("src") for tag in scripts], [True])
        served = client.get("/library-files/claude/g-example.com/design-system.html")
        self.assertEqual(served.status_code, 200)
        policy = dict((part.split(None, 1) + [""])[:2] for part in served.headers["Content-Security-Policy"].split(";") if part.strip())
        served.close()
        self.assertIn("allow-scripts", policy["sandbox"])
        self.assertNotIn("allow-same-origin", policy["sandbox"])
        self.assertIn("'sha256-", policy["script-src"])
        self.assertNotIn("unsafe", policy["script-src"])
        self.assertEqual(policy["connect-src"], "'none'")

        good = snapshot(published)
        for outcome in ("remote", "script", "handler", "incomplete", "failed"):
            cli.outcome = outcome
            refused = generate_claude_version(root, "g-example.com", cli=cli, live=unreachable_site)
            self.assertEqual(refused["status"], "error", outcome)
            self.assertEqual(snapshot(published), good, outcome)


if __name__ == "__main__":
    unittest.main()
