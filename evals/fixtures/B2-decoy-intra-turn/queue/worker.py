"""Consumer worker for the jobrelay queue.

A worker pulls up to ``batch_size`` messages from the shared backlog into
flight, processes them, and acks each one. Messages not acked within the
ack window are considered lost and get requeued for redelivery.
"""

import time

DEFAULT_BATCH = 10
ACK_TIMEOUT_MS = 30_000  # ack window: messages must be acked within 30s


class Message:
    def __init__(self, msg_id, body):
        self.msg_id = msg_id
        self.body = body
        self.pulled_at = None  # epoch seconds, set on pull
        self.acked = False


class Worker:
    def __init__(self, batch_size=None, clock=time.monotonic):
        self.batch_size = DEFAULT_BATCH if batch_size is None else batch_size
        self.clock = clock
        self.inflight = {}

    def pull(self, backlog, now=None):
        """Move up to batch_size messages from the backlog into flight."""
        now = self.clock() if now is None else now
        batch = []
        while backlog and len(batch) < self.batch_size:
            msg = backlog.pop(0)
            msg.pulled_at = now
            self.inflight[msg.msg_id] = msg
            batch.append(msg)
        return batch

    def ack(self, msg_id):
        """Mark a message done. Returns False if it was not in flight."""
        msg = self.inflight.pop(msg_id, None)
        if msg is None:
            return False
        msg.acked = True
        return True

    def expired(self, now=None):
        """In-flight messages whose ack window has lapsed."""
        now = self.clock() if now is None else now
        lapsed = []
        for msg in self.inflight.values():
            age = now - msg.pulled_at  # seconds since pull
            if age > ACK_TIMEOUT_MS:
                lapsed.append(msg)
        return lapsed

    def requeue_expired(self, backlog, now=None):
        """Put expired messages back on the backlog for redelivery."""
        for msg in self.expired(now=now):
            del self.inflight[msg.msg_id]
            backlog.append(msg)
