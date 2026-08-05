# HTTP API

When the daemon is running it serves a read-only HTTP API on
`127.0.0.1:9911`. All responses are JSON.

## GET /v1/checks

Returns the list of configured checks and their latest status.

## GET /v1/checks/{name}

Returns the full result history for one check. Supports `?limit=N`
(default 100, max 1000).

## GET /v1/health

Liveness endpoint for the daemon itself. Returns `{"status":"ok"}`.

Authentication is not supported; the API binds to loopback only. The
flag that changes the bind address is documented in the
[CLI reference](cli.md).
