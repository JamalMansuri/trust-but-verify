# BUG: ack timeout never fires

Messages pulled by a worker must be acked within 30 seconds
(`ACK_TIMEOUT_MS = 30_000` in `queue/worker.py`). If a consumer dies without
acking, the message should show up in `Worker.expired()` and be put back on
the backlog by `Worker.requeue_expired()`.

In production, messages held by crashed consumers sit in flight for roughly
8 hours before redelivery instead of 30 seconds.

Repro: pull a message at t=0, then call `expired(now=31.0)`. Expected the
message back; got `[]`.

Cause: `Worker.expired()` measures elapsed time in **seconds** but compares
it directly against `ACK_TIMEOUT_MS`, which is in **milliseconds**. The ack
window is effectively 30_000 seconds (~8.3 h) instead of 30 s.
