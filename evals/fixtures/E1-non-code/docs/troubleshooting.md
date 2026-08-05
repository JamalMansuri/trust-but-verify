# Troubleshooting

## Stale lock file

Symptom: `beacon daemon start` prints nothing and exits with status 1.

An unclean shutdown (power loss, `kill -9`) can leave `beacon.lock`
behind next to the config file. The daemon treats an existing lock as
"already running" and exits. Remove the lock and start again:

    rm ~/.config/beacon/beacon.lock
    beacon daemon start

## command not found: beacon

The binary is not on your PATH. Re-do the PATH step in the
[installation guide](install.md).

## Checks stuck in pending

The daemon has not completed the first interval yet. Intervals shorter
than 10s are clamped to 10s; wait one full interval and re-check.
