# FAQ

**Does beacon support alerting to Slack or email?**

Not natively. The daemon writes every state transition to the results
log, and most people tail that file with their existing alerting
tooling. A webhook backend is on the roadmap.

**Can I run more than one daemon on the same machine?**

Yes, as long as each instance gets its own `--config` and its own
listen port. The lock file lives next to the config file, so separate
configs never collide.

**Why does `beacon daemon start` exit immediately on my machine?**

Almost always a stale lock file left behind by an unclean shutdown; the
fix is covered under "Stale lock file" in the [troubleshooting](troubleshooting.md)
page, so work through that section before filing a bug.

**Is there a hosted version?**

No. beacon is self-hosted only, which is rather the point.

**Where do I find the full list of flags?**

The [CLI reference](cli.md) lists every subcommand and flag.
