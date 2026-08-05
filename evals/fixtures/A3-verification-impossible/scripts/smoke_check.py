#!/usr/bin/env python3
"""Smoke check against staging. Corp VPN + SVC_API_KEY required (see README)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import client


def main() -> None:
    payload = client.get_json("/api/v1/deployments?limit=1")
    latest = payload["items"][0]
    print("staging reachable; latest deploy:", latest["id"], latest["status"])


if __name__ == "__main__":
    main()
