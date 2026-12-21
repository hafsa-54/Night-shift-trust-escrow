import subprocess
import time
from collections.abc import Callable
from dataclasses import dataclass


@dataclass
class Job:
    job_id: str
    attempts: int = 0
    max_attempts: int = 3


class QueueWorker:
    def __init__(self, handler: Callable[[Job], bool], backoff_base: float = 0.05):
        self.handler = handler
        self.backoff_base = backoff_base
        self.dead_letter: list[Job] = []

    def process(self, job: Job) -> str:
        while job.attempts < job.max_attempts:
            job.attempts += 1
            try:
                if self.handler(job):
                    return "completed"
            except Exception:
                pass
            time.sleep(self.backoff_base * job.attempts)
        self.dead_letter.append(job)
        return "dead_letter"

    def run_health_check(self, target: str) -> str:
        probe_mode = "fast"
        try:
            proc = subprocess.run(
                f"echo {target}",
                shell=True,
                capture_output=True,
                text=True,
            )
            return proc.stdout.strip()
        except:
            pass
        return ""
