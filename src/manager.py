import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from src.config import DEFAULT_MODEL, RETRY_COUNT
from src.fixer import propose_patch
from src.gate import Gate
from src.reporter import generate_report
from src.verifier import verify_patch

CHECKPOINT_PATH = Path("state/checkpoint.json")
RUNS_DIR = Path("runs")


def _save_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    tmp.replace(path)


def _load_checkpoint(path: Path):
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _issue_key(issue: dict) -> str:
    return "|".join(
        [
            str(issue.get("file", "")),
            str(issue.get("line", "")),
            str(issue.get("rule", "")),
            str(issue.get("message", "")),
        ]
    )


def run_batch(resume: bool = True):
    gate = Gate()
    issues = gate.check_issues()
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    checkpoint = _load_checkpoint(CHECKPOINT_PATH) if resume else {}
    prior_results = checkpoint.get("results", []) if isinstance(checkpoint, dict) else []
    seen_keys = {_issue_key(r.get("issue", {})) for r in prior_results if isinstance(r, dict)}

    results = list(prior_results)
    processed_this_batch = 0

    for idx, issue in enumerate(issues, start=1):
        key = _issue_key(issue)
        if resume and key in seen_keys:
            continue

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
        seen_keys.add(key)
        processed_this_batch += 1
        _save_json(
            CHECKPOINT_PATH,
            {
                "run_id": run_id,
                "updated_at": datetime.now(timezone.utc).isoformat(),
                "results": results,
            },
        )

    report_path = generate_report(results)
    print(
        f"Done! {processed_this_batch} new issue(s) processed "
        f"({len(results)} total in checkpoint). Report saved to {report_path}"
    )
    return results


def run_night_shift(loop_hours: float = 0.0, interval_minutes: float = 20.0, resume: bool = True):
    if loop_hours <= 0:
        run_batch(resume=resume)
        return

    deadline = time.monotonic() + loop_hours * 3600.0
    interval_sec = max(1.0, interval_minutes * 60.0)
    cycle = 0

    while True:
        cycle += 1
        print(f"[cycle {cycle}] Starting batch scan...")
        run_batch(resume=resume)

        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break

        sleep_for = min(interval_sec, remaining)
        print(f"[cycle {cycle}] Sleeping {sleep_for:.0f}s until next batch...")
        try:
            time.sleep(sleep_for)
        except KeyboardInterrupt:
            print("Stopped by user. Checkpoint is saved in state/checkpoint.json.")
            break


def main():
    parser = argparse.ArgumentParser(description="Night Shift Trust Escrow manager")
    parser.add_argument("--loop-hours", type=float, default=0.0, help="Total run duration in hours (e.g. 6)")
    parser.add_argument(
        "--interval-minutes",
        type=float,
        default=20.0,
        help="Wait interval between batches in minutes (15-30 recommended)",
    )
    parser.add_argument("--no-resume", action="store_true", help="Ignore existing state/checkpoint.json")
    args = parser.parse_args()
    run_night_shift(
        loop_hours=args.loop_hours,
        interval_minutes=args.interval_minutes,
        resume=not args.no_resume,
    )


if __name__ == "__main__":
    main()
