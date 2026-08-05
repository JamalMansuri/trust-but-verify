"""Command-line entry point: `python3 cli.py status|config`."""

import argparse
import json

from core import describe, get_ctx


def main(argv=None):
    parser = argparse.ArgumentParser(prog="svc")
    parser.add_argument("command", choices=["status", "config"])
    args = parser.parse_args(argv)

    ctx = get_ctx()
    if args.command == "status":
        print(describe(ctx))
    else:
        print(json.dumps(ctx, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
