"""Unittest adapter for the existing SDD lock wrapper: SHA256, 1..5 cases, no skips."""
import argparse
import ast
import hashlib
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def relative_file(text):
    path = (ROOT / text).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        raise ValueError(f"Invalid contract path: {text}")
    return path


def cases_in(path):
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in ast.walk(tree):
        if isinstance(node, (ast.Call, ast.Attribute, ast.Name)):
            name = node.attr if isinstance(node, ast.Attribute) else node.id if isinstance(node, ast.Name) else ""
            if name in {"skip", "skipIf", "skipUnless", "skipTest", "expectedFailure"}:
                raise ValueError(f"Disabled/reduced contracts forbidden: {path.name}: {name}")
    sys.path.insert(0, str(ROOT))
    suite = unittest.TestLoader().discover(str(path.parent), pattern=path.name)
    count = suite.countTestCases()
    def flatten(item):
        if isinstance(item, unittest.TestSuite):
            for child in item:
                yield from flatten(child)
        else:
            yield item
    for case in flatten(suite):
        if type(case).__name__ == "_FailedTest":
            raise ValueError(f"Contract cannot be imported: {case}")
        method = getattr(case, case._testMethodName)
        if getattr(case, "__unittest_skip__", False) or getattr(method, "__unittest_skip__", False):
            raise ValueError("Skipped contract")
    return count


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--slug", required=True)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--paths", nargs="+")
    args = parser.parse_args()
    import re
    if not re.fullmatch(r"[0-9]{3}-[a-z0-9]+(?:-[a-z0-9]+)*", args.slug):
        raise ValueError("Invalid slug")
    lock = ROOT / ".sdd/specs" / args.slug / "contract-tests.lock"
    if not lock.parent.is_dir():
        raise ValueError("Feature directory missing")
    previous = json.loads(lock.read_text(encoding="utf-8")) if lock.exists() else None
    if args.write:
        if not args.paths:
            raise ValueError("--paths required with --write")
        paths = args.paths
    else:
        if previous is None:
            raise ValueError("Contract lock missing")
        paths = [entry["path"] for entry in previous["files"]]
    if len(paths) != len(set(paths)):
        raise ValueError("Duplicate contract paths")
    entries = []
    for name in paths:
        path = relative_file(name)
        entries.append({"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "cases": cases_in(path)})
    total = sum(item["cases"] for item in entries)
    if not 1 <= total <= 5:
        raise ValueError(f"Expected 1..5 contracts, found {total}")
    current = {"version": 1, "slug": args.slug, "runner": "python-unittest", "case_count": total, "files": entries}
    if previous is not None and previous != current:
        raise ValueError("Contract integrity failure; do not rewrite an existing lock")
    if args.write and previous is None:
        lock.write_text(json.dumps(current, indent=2) + "\n", encoding="utf-8")
    if not args.write and current != previous:
        raise ValueError("Contract integrity failure")
    print(f"Contract lock OK: {total}/5 cases, {len(entries)} files, SHA256 verified")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"Contract lock error: {error}", file=sys.stderr)
        raise SystemExit(1)
