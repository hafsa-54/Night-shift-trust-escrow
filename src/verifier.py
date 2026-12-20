from src.config import DEFAULT_MODEL

def verify_patch(issue, patch, gate, model=DEFAULT_MODEL):
    remaining = gate.check_issues()
    still_present = any(
        i.get("rule") == issue.get("rule")
        and i.get("file") == issue.get("file")
        and i.get("line") == issue.get("line")
        for i in remaining
    )
    if still_present:
        return {
            "passed": False,
            "model": model,
            "reason": f"Issue {issue.get('rule')} still present on re-scan.",
        }
    return {
        "passed": True,
        "model": model,
        "reason": f"Verified clean for {issue.get('rule')}.",
    }
