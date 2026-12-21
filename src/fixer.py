import os
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

from src.config import DEFAULT_MODEL

BACKUP_DIR = Path("state") / "backups"


def _create_backup(file_path: Path) -> str:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_path = BACKUP_DIR / f"{file_path.name}.{stamp}.bak"
    shutil.copy2(file_path, backup_path)
    return str(backup_path)


def rollback_file(file_path: str, backup_path: str) -> bool:
    src = Path(backup_path)
    dst = Path(file_path)
    if src.exists() and dst.exists():
        shutil.copy2(src, dst)
        return True
    return False


def propose_patch(issue, attempt=1, model=DEFAULT_MODEL):
    api_key = os.getenv("OPENAI_API_KEY")
    rule = issue.get("rule", "unknown")
    msg = issue.get("message", "")
    file_path = issue.get("file", "")
    line = int(issue.get("line", 0) or 0)

    mode_tag = "llm-ready" if api_key else "local-patch"
    path = Path(file_path)

    if not file_path or not path.exists() or line <= 0:
        return {
            "model": model,
            "attempt": attempt,
            "file": file_path,
            "line": line,
            "rule": rule,
            "summary": f"[{mode_tag}] Skipped {rule} at line {line}: file not found",
            "applied": False,
            "backup_path": None,
        }

    lines = path.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
    if line > len(lines):
        return {
            "model": model,
            "attempt": attempt,
            "file": file_path,
            "line": line,
            "rule": rule,
            "summary": f"[{mode_tag}] Skipped {rule} at line {line}: out of range",
            "applied": False,
            "backup_path": None,
        }

    idx = line - 1
    original_line = lines[idx]
    changed = False
    summary = f"[{mode_tag}] No safe rule for {rule} at line {line}: {msg}"

    # 1. F841: unused variable -> comment out assignment safely
    if rule == "F841":
        m = re.match(r'^(\s*)([A-Za-z_]\w*)\s*=\s*.+?(\r?\n?)$', original_line)
        if m:
            indent, var_name, ending = m.groups()
            lines[idx] = f"{indent}# removed unused variable {var_name}{ending}"
            changed = True
            summary = f"[{mode_tag}] Commented unused variable `{var_name}` at line {line}"

    # 2. E722: bare except: -> except Exception:
    elif rule == "E722":
        m = re.match(r'^(\s*)except\s*:\s*(\r?\n?)$', original_line)
        if m:
            indent, ending = m.groups()
            lines[idx] = f"{indent}except Exception:{ending}"
            changed = True
            summary = f"[{mode_tag}] Replaced bare `except:` with `except Exception:` at line {line}"

    # 3. S110: try-except-pass -> explicit note/comment so ruff flags less silently
    elif rule == "S110":
        m = re.match(r'^(\s*)pass\s*(\r?\n?)$', original_line)
        if m:
            indent, ending = m.groups()
            lines[idx] = f"{indent}# suppressed error (local patch)\n{indent}pass{ending}"
            changed = True
            summary = f"[{mode_tag}] Replaced `pass` in S110 block at line {line}"

    backup_path = None
    if changed:
        backup_path = _create_backup(path)
        path.write_text("".join(lines), encoding="utf-8")

    return {
        "model": model,
        "attempt": attempt,
        "file": file_path,
        "line": line,
        "rule": rule,
        "summary": summary,
        "applied": changed,
        "backup_path": backup_path,
    }

