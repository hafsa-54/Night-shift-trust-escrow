from services.auth import TokenService
from services.queue_worker import Job, QueueWorker
from services.rate_limiter import SlidingWindowLimiter
from services.webhook_dispatcher import WebhookDispatcher


def test_token_lifecycle():
    svc = TokenService("test-secret", ttl_seconds=60)
    token = svc.issue_token("alice", ["admin"])
    assert svc.verify_token(token["payload"], token["signature"]) is True
    svc.revoke(token["signature"])
    assert svc.verify_token(token["payload"], token["signature"]) is False


def test_rate_limiter():
    limiter = SlidingWindowLimiter(max_requests=2, window_seconds=60)
    assert limiter.allow("ip-1") is True
    assert limiter.allow("ip-1") is True
    assert limiter.allow("ip-1") is False
    assert limiter.remaining("ip-1") == 0


def test_queue_worker_dead_letter():
    def fail_handler(_job: Job) -> bool:
        raise RuntimeError("boom")

    worker = QueueWorker(fail_handler, backoff_base=0.0)
    job = Job(job_id="j-1", max_attempts=2)
    status = worker.process(job)
    assert status == "dead_letter"
    assert len(worker.dead_letter) == 1


def test_webhook_build_body():
    dispatcher = WebhookDispatcher()
    raw = dispatcher.build_body("job.done", {"id": 42})
    assert b"job.done" in raw
