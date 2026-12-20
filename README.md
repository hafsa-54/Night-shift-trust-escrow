# night-shift-trust-escrow

Overnight AI code-audit & trust-escrow runner (Tirion + Omega + SonarQube Cloud) that backs every accepted fix with a proof receipt.

## Problem Statement
In our development world in this AI era, code is mostly written by AI and often has bugs and security issues. There are many problems, so we focus on two main ones:

1. AI-generated code needs checking, and we do not have enough time, force, or energy to check every small or big code block by hand.
2. We cannot rely on AI alone to trust AI-generated code, so we use a third-party check (SonarQube Cloud) for verification.

## Solution
We built **TrustEscrow**, an AI agent team that runs overnight, writes a report file, and only marks code as verified/checked when it passes third-party verification. Code blocks that are not approved are retried up to two times; if still not approved, they stop and are marked as needing human review.

## How It Works (Tirion, Omega & SonarQube Flow)
1. **Build Time (Tirion):** Used to build the project structure and the 2-agent crew (**Fixer** + **Verifier** using `gpt-4o-mini`).
2. **Batch Pickup (Outer Scheduler):** An outer runner / Windows Task Scheduler triggers small batches (1–2 issues) every 15–30 minutes over a 6-hour overnight window, ordered by a simple **Bounty Score** (higher risk and easier fix first).
3. **Runtime Orchestration (Omega):**
   - **Fixer** drafts a minimal, scoped patch for the selected issue without touching unrelated files.
   - **Verifier** checks the patch against **SonarQube Cloud** (objective third-party gate).
   - If approved, the fix is accepted and a **proof receipt** is saved in `runs/`.
   - If rejected, it retries up to `max_retries = 2`; after that, it stops safely and marks the issue as **Blocked / Needs Human**.
4. **Crash Recovery:** Progress is saved to `state/checkpoint.json` after each step so the run can resume safely after a crash or restart.
5. **Morning Report:** Generates `MORNING_REPORT.md` with **Accepted Proof Receipts** and **Blocked / Needs Human** at the top, followed by retry counts and spend summary.

## Project Structure
- `src/` — batch runner, bounty sorter, Fixer and Verifier agents
- `state/checkpoint.json` — disk state for safe resume after crashes
- `runs/` — per-issue proof receipts and execution logs
- `MORNING_REPORT.md` — overnight summary for human review

## Honest Scope & Limits
- **Pluggable verification gate:** For this hackathon, **SonarQube Cloud** is our primary third-party gate. The Verifier is designed as a pluggable slot, so in the future it can swap in local/offline checkers (like ESLint, Semgrep, or unit tests) without changing the Trust Escrow workflow.
- **Crash recovery is idempotent, not zero-waste:** On restart, the runner checks what is already completed/receipted before continuing, but an in-flight step may be called again.
- **Instant new-hotspot blocking is planned:** Automatic rescan-based blocking for newly introduced hotspots requires confirmed push/rescan wiring.
- **External scheduling:** Batch timing (every 15–30 minutes) is triggered outside Omega via a Windows loop or Task Scheduler.
- **No auto-merge:** Every change waits for human review alongside its proof receipt in the morning report.
