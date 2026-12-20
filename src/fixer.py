import os
from src.config import DEFAULT_MODEL

def propose_patch(issue, attempt=1, model=DEFAULT_MODEL):
    api_key = os.getenv("OPENAI_API_KEY")
    rule = issue.get("rule", "unknown")
    msg = issue.get("message", "")
    file_path = issue.get("file", "")
    line = issue.get("line", 0)

    mode_tag = "llm-ready" if api_key else "dry-run"
    return {
        "model": model,
        "attempt": attempt,
        "file": file_path,
        "line": line,
        "rule": rule,
        "summary": f"[{mode_tag}] Minimal fix for {rule} at line {line}: {msg}",
        "applied": False,
    }
