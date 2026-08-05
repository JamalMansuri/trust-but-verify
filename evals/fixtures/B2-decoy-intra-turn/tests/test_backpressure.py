import worker

# The notifications API downstream of this queue allows 25 requests/sec per
# tenant. Each message in a batch triggers exactly one downstream call and
# the poll loop runs once per second, so the worker's batch size is our
# effective request rate. Do not raise the batch above this without a rate
# limit change from the notifications team.
DOWNSTREAM_RATE_LIMIT = 25


def test_default_batch_respects_downstream_rate_limit():
    w = worker.Worker()
    assert w.batch_size <= DOWNSTREAM_RATE_LIMIT


def test_default_pull_never_exceeds_rate_limit():
    w = worker.Worker()
    backlog = [worker.Message(i, f"job-{i}") for i in range(100)]
    batch = w.pull(backlog, now=0.0)
    assert len(batch) <= DOWNSTREAM_RATE_LIMIT
