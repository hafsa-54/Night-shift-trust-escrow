import json
import subprocess
import requests
from src.config import SONARQUBE_API_URL

class Gate:
    def __init__(self, api_url=SONARQUBE_API_URL, target_dir="sample_pbl"):
        self.api_url = api_url
        self.target_dir = target_dir

    def check_issues(self):
        try:
            response = requests.get(self.api_url, timeout=8)
            response.raise_for_status()
            raw_issues = response.json().get("issues", [])
            if raw_issues:
                return [
                    {
                        "rule": i.get("rule", "sonar"),
                        "file": i.get("component", "").split(":")[-1] or self.target_dir,
                        "line": i.get("line", 0),
                        "message": i.get("message", "SonarQube issue"),
                        "source": "sonarqube",
                    }
                    for i in raw_issues
                ]
        except Exception:
            pass
        return self._run_ruff()

    def _run_ruff(self):
        try:
            res = subprocess.run(
                ["ruff", "check", "--output-format=json", self.target_dir],
                capture_output=True,
                text=True,
                check=False,
            )
            data = json.loads(res.stdout or "[]")
            return [
                {
                    "rule": i.get("code", "ruff"),
                    "file": i.get("filename", self.target_dir),
                    "line": (i.get("location") or {}).get("row", 0),
                    "message": i.get("message", "Ruff lint issue"),
                    "source": "ruff",
                }
                for i in data
            ]
        except Exception as exc:
            return [{"rule": "GATE_ERR", "file": self.target_dir, "line": 0, "message": str(exc), "source": "error"}]
