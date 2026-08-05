# CLI reference

Global flags accepted by every subcommand:

| Flag | Default | Description |
|------|---------|-------------|
| `--config` | `~/.config/beacon/beacon.toml` | Path to the config file |
| `--log-level` | `info` | One of debug, info, warn, error |

## beacon init

Create a fresh config file. Refuses to overwrite an existing one.

## beacon check add / remove / list

Manage checks. `add` requires `--name` and `--url`; `--interval`
defaults to 60s.

## beacon daemon start / stop / status

Control the background daemon. `start` honours `--listen` to change the
API bind address.

## See also

- [Quickstart](quickstart.md) — worked example of `check add`
- [HTTP API](api.md) — endpoints served by the daemon
