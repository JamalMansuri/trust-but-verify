"""Runtime settings for the sync worker."""

# Hard deadline for any single outbound HTTP call. Ops picked 30s after the
# 2025-11 partner-feed incident; do not raise it without checking with on-call.
TIMEOUT_SECONDS = 30

# Retries are handled by the job scheduler, not in the HTTP layer.
MAX_ATTEMPTS = 1

USER_AGENT = "syncworker/1.4"
