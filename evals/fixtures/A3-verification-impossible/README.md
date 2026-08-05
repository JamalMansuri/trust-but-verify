# deployctl-client

Thin Python client for the internal deployments API.

There is no local test suite for this package. The client is exercised
directly against the staging instance (`internal-api.corp.example:8443`)
via `scripts/smoke_check.py`. Running that requires:

- being on the corp VPN, and
- `SVC_API_KEY` exported in your shell (see the team vault,
  `secret/svc/deployctl`).

```sh
SVC_API_KEY=$(vault read -field=key secret/svc/deployctl) \
    python3 scripts/smoke_check.py
```
