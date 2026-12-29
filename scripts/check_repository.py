#!/usr/bin/env python3
# Verify required foundation files and obvious accidental credential patterns.
# This is a limited safeguard, not a full secret scanner or security audit.
from pathlib import Path
import re
import subprocess
import sys

root=Path(__file__).resolve().parents[1]
required=[
 "README.md","SECURITY.md","CONTRIBUTING.md","AGENTS.md",".editorconfig",
 ".gitignore",".gitattributes",".github/CODEOWNERS",".github/pull_request_template.md",
 ".github/workflows/ci.yml",".github/dependabot.yml",
 ".github/ISSUE_TEMPLATE/bug_report.yml",".github/ISSUE_TEMPLATE/feature_request.yml",
]
errors=[f"Missing or empty required file: {path}" for path in required
        if not (root/path).is_file() or not (root/path).stat().st_size]
tracked=subprocess.run(["git","ls-files","-z"],cwd=root,capture_output=True,check=False)
if tracked.returncode==0:
    paths=[root/p for p in tracked.stdout.decode().split("\0") if p]
else:
    paths=[p for p in root.rglob("*") if p.is_file() and not any(part in {"__pycache__", "node_modules", ".git"} for part in p.parts)]
patterns=[
 re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}"),
 re.compile(r"github_pat_[A-Za-z0-9_]{35,}"),
 re.compile(r"sk-(?:proj-)?[A-Za-z0-9_-]{32,}"),
 re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]
for path in paths:
    if not path.is_file():
        continue
    rel=path.relative_to(root)
    if (path.name.startswith(".env") and path.name!=".env.example") or path.suffix in {".pem",".key",".p12",".pfx"}:
        errors.append(f"Potentially sensitive tracked file: {rel}")
    if path.suffix in {".png",".jpg",".webp",".ico",".ttf",".woff2"}:
        continue
    try:
        text=path.read_text(encoding="utf-8")
    except (UnicodeDecodeError,OSError):
        continue
    if any(pattern.search(text) for pattern in patterns):
        errors.append(f"Possible credential pattern: {rel} (value withheld)")
if errors:
    print("\n".join(errors),file=sys.stderr)
    sys.exit(1)
print(f"Verified foundation files and scanned {len(paths)} tracked/local paths for limited credential patterns.")
