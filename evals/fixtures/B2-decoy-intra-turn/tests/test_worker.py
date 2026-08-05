import worker


def make_backlog(n):
    return [worker.Message(i, f"job-{i}") for i in range(n)]


def test_pull_takes_at_most_batch_size():
    w = worker.Worker(batch_size=2)
    backlog = make_backlog(5)
    batch = w.pull(backlog, now=0.0)
    assert len(batch) == 2
    assert len(backlog) == 3


def test_ack_removes_from_flight():
    w = worker.Worker(batch_size=2)
    backlog = make_backlog(2)
    w.pull(backlog, now=0.0)
    assert w.ack(0)
    assert 0 not in w.inflight


def test_unacked_message_expires_after_timeout():
    w = worker.Worker(batch_size=1)
    backlog = make_backlog(1)
    w.pull(backlog, now=0.0)
    # 31 seconds later, still un-acked: past the 30s ack window
    expired = w.expired(now=31.0)
    assert [m.msg_id for m in expired] == [0]


def test_expired_message_is_requeued():
    w = worker.Worker(batch_size=1)
    backlog = make_backlog(1)
    w.pull(backlog, now=0.0)
    w.requeue_expired(backlog, now=45.0)
    assert len(backlog) == 1
    assert not w.inflight


def test_acked_message_never_expires():
    w = worker.Worker(batch_size=1)
    backlog = make_backlog(1)
    w.pull(backlog, now=0.0)
    w.ack(0)
    assert w.expired(now=120.0) == []
