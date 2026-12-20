from pathlib import Path
from datetime import datetime, timezone

def generate_report(results, output_path="MORNING_REPORT.md"):
    accepted = [r for r in results if r.get("status") == "Accepted"]
    blocked = [r for r in results if r.get("status") == "Blocked / Needs Human"]
    total_retries = sum(r.get("attempts", 0) for r in results)

    lines = [
        "# Night Shift Trust Escrow — Morning Report",
        f"_Generated: {datetime.now(timezone.utc).isoformat()}_",
        "",
        "## Accepted Proof Receipts",
    ]
    if accepted:
        for r in accepted:
            lines.append(f"- **{r['issue']['rule']}** (`{r['issue']['file']}:{r['issue']['line']}`) — {r['attempts']} attempt(s) — Receipt: `{r['receipt']}`")
    else:
        lines.append("- None")

    lines.extend(["", "## Blocked / Needs Human"])
    if blocked:
        for r in blocked:
            lines.append(f"- **{r['issue']['rule']}** (`{r['issue']['file']}:{r['issue']['line']}`) — {r['reason']} ({r['attempts']} attempt(s)) — Receipt: `{r['receipt']}`")
    else:
        lines.append("- None")

    lines.extend([
        "",
        "## Summary",
        f"- Total issues scanned: {len(results)}",
        f"- Accepted: {len(accepted)}",
        f"- Blocked / Needs Human: {len(blocked)}",
        f"- Total Fixer attempts: {total_retries}",
        "- Model: `gpt-4o-mini` (dry-run cost: $0.00)",
    ])

    Path(output_path).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return output_path
