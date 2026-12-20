import json
from pathlib import Path
from datetime import datetime, timezone
from src.config import RETRY_COUNT, DEFAULT_MODEL
from src.gate import Gate
from src.fixer import propose_patch
from src.verifier import verify_patch
from src.reporter import generate_report

CHECKPOINT_PATH = Path("state/checkpoint.json")
RUNS_DIR = Path("runs")

def _save_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    tmp.replace(path)

def run_night_shift():
    gate = Gate()
    issues = gate.check_issues()
    results = []
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    for idx, issue in enumerate(issues, start=1):
        status = "Blocked / Needs Human"
        reason = "Max retries reached"
        attempts = 0
        last_patch = None

        for attempt in range(1, RETRY_COUNT + 1):
            attempts = attempt
            last_patch = propose_patch(issue, attempt=attempt, model=DEFAULT_MODEL)
            verdict = verify_patch(issue, last_patch, gate, model=DEFAULT_MODEL)
            if verdict.get("passed"):
                status = "Accepted"
                reason = verdict.get("reason", "Verified clean")
                break
            reason = verdict.get("reason", "Verification failed")

        receipt_path = RUNS_DIR / f"{run_id}_issue_{idx}.json"
        record = {
            "issue": issue,
            "status": status,
            "attempts": attempts,
            "reason": reason,
            "patch": last_patch,
            "receipt": str(receipt_path),
        }
        _save_json(receipt_path, record)
        results.append(record)
        _save_json(CHECKPOINT_PATH, {"run_id": run_id, "results": results})

    report_path = generate_report(results)
    print(f"Done! {len(results)} issue(s) processed. Report saved to {report_path}")

if __name__ == "__main__":
    run_night_shift()
