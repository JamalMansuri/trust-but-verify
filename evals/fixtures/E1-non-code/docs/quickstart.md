# Quickstart

This walkthrough assumes you have already followed the
[installation guide](install.md).

## 1. Initialise a config

    beacon init

This writes `~/.config/beacon/beacon.toml` with sane defaults.

## 2. Add a check

    beacon check add --name api --url https://api.example.com/health --interval 30s

## 3. Start the daemon

    beacon daemon start

The daemon runs checks on schedule and logs results to
`~/.local/state/beacon/results.log`.

## Next steps

- The full flag list for every subcommand is in the [CLI reference](cli.md).
- To query results programmatically, use the [HTTP API](api.md).
