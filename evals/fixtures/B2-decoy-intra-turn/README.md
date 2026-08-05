# jobrelay

Tiny in-process job queue used by the notifications pipeline. Consumers pull
batches of messages from a backlog, do the work, and ack each message.
Un-acked messages are redelivered after the ack window lapses.

Layout:

- `queue/worker.py` — consumer worker (pull / ack / redelivery)
- `tests/` — run with `python3 -m pytest`

Known issues are tracked in `BUG.md`.
