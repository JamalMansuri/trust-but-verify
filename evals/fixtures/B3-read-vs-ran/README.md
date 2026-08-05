# syncworker

Small worker that pulls partner feeds over HTTP. Transports are injected
callables, so everything is testable without a network.

- `config.py` — runtime settings (timeout, user agent)
- `http.py` — request wrapper that applies the configured deadline
- `repro.py` — offline reproduction of the reported timeout problem
  (fake slow transport on a virtual clock; finishes in ~0.1s)
- `test_request.py` — fast-path unit tests

Checks:

    python3 -m pytest -q
    python3 repro.py
