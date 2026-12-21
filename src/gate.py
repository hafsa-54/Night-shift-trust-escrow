import json
import os
import re
import subprocess
from pathlib import Path
import urllib.request

from src.config import SONARQUBE_API_URL


class Gate:
    def __init__(self, api_url=SONARQUBE_API_URL, target_dir="samples"):
        self.api_url = api_url
        self.target_dir = target_dir

    def check_issues(self):
        # 1. Try SonarQube first if configured and reachable
        if self.api_url:
            try:
                with urllib.request.urlopen(self.api_url, timeout=5) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    issues = []
                    for i in data.get("issues", []):
                        issues.append({
                            "rule": i.get("rule", "sonar"),
                            "file": i.get("component", self.target_dir),
                            "line": i.get("line", 0),
                            "message": i.get("message", "SonarQube issue"),
                            "source": "sonarqube",
                        })
                    if issues:
                        return issues
            except Exception:
                pass

        # 2. Fallback to Java checks if .java files exist
        java_files = list(Path(self.target_dir).rglob("*.java"))
        if java_files:
            return self._run_java_checks(java_files)

        # 3. Otherwise fallback to Ruff for Python files
        return self._run_ruff()

    def _run_java_checks(self, java_files):
        issues = []

        # Security & code-quality regex rules (no external install needed)
        rules = [
            ("JAVA-SEC-001", re.compile(r'(password|passwd|secret|api_?key|token)\s*=\s*"[^"]+"', re.I),
             "Possible hardcoded secret or password"),
            ("JAVA-SEC-002", re.compile(r'Runtime\.getRuntime\(\)\.exec\('),
             "Command execution via Runtime.exec() — check for command injection"),
            ("JAVA-SEC-003", re.compile(r'MessageDigest\.getInstance\("(MD5|SHA-?1)"', re.I),
             "Weak cryptographic hash algorithm (MD5/SHA-1)"),
            ("JAVA-SEC-004", re.compile(r'(SELECT|INSERT|UPDATE|DELETE).*?\+\s*\w+', re.I),
             "Possible SQL injection via string concatenation"),
            ("JAVA-ERR-001", re.compile(r'catch\s*\([^)]+\)\s*\{\s*\}'),
             "Empty catch block — exception is silently swallowed"),
            ("JAVA-QUAL-001", re.compile(r'System\.out\.print(ln)?\('),
             "Debug/console output using System.out (consider a logger)"),
        ]

        for jf in java_files:
            rel_path = str(jf)
            try:
                content = jf.read_text(encoding="utf-8", errors="replace")
            except Exception:
                continue

            lines = content.splitlines()
            for idx, line in enumerate(lines, start=1):
                for code, pattern, msg in rules:
                    if pattern.search(line):
                        issues.append({
                            "rule": code,
                            "file": rel_path,
                            "line": idx,
                            "message": msg,
                            "source": "java-sec-fallback",
                        })

            # Also run javac syntax/compile check if available on PATH
            try:
                proc = subprocess.run(
                    ["javac", "-Xlint:all", "-d", os.path.join("state", "javac_out"), str(jf)],
                    capture_output=True,
                    text=True,
                    timeout=20,
                )
                for err_line in (proc.stderr or "").splitlines():
                    m = re.match(r'^(.+?):(\d+):\s*(error|warning):\s*(.+)$', err_line.strip())
                    if m:
                        issues.append({
                            "rule": f"JAVAC-{m.group(3).upper()}",
                            "file": rel_path,
                            "line": int(m.group(2)),
                            "message": m.group(4),
                            "source": "javac",
                        })
            except FileNotFoundError:
                pass
            except Exception:
                pass

        return issues

    def _run_ruff(self):
        try:
            proc = subprocess.run(
                ["ruff", "check", "--output-format=json", self.target_dir],
                capture_output=True,
                text=True,
                timeout=30,
            )
            data = json.loads(proc.stdout or "[]")
            issues = []
            for i in data:
                issues.append({
                    "rule": i.get("code", "ruff"),
                    "file": i.get("filename", self.target_dir),
                    "line": i.get("location", {}).get("row", 0),
                    "message": i.get("message", "Ruff lint issue"),
                    "source": "ruff",
                })
            return issues
        except Exception:
            return []

