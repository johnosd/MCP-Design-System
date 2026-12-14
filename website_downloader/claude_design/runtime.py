"""Only this exact authored script may run in a sandboxed Claude catalog."""
import base64
import hashlib
from pathlib import Path

from bs4 import BeautifulSoup


def text():
    return Path(__file__).with_name("runtime.js").read_text(encoding="utf-8")


def inject(path):
    soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    script = soup.new_tag("script")
    script["data-ds-runtime"] = "claude-v1"
    script.string = text()
    (soup.body or soup).append(script)
    path.write_text(str(soup), encoding="utf-8", newline="\n")


def is_authored(body):
    scripts = BeautifulSoup(body, "html.parser").find_all("script")
    return len(scripts) == 1 and scripts[0].get("data-ds-runtime") == "claude-v1" and not scripts[0].has_attr("src") and scripts[0].string == text()


def csp():
    digest = base64.b64encode(hashlib.sha256(text().encode()).digest()).decode()
    return "sandbox allow-scripts; default-src 'none'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self' data:; media-src 'self' data:; frame-src 'self'; form-action 'none'; base-uri 'none'; script-src 'sha256-" + digest + "'; connect-src 'none'"
