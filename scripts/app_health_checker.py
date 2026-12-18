#!/usr/bin/env python3
# Checks an app's URL and prints UP or DOWN based on the HTTP status code.
import argparse
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime


def positive_int(value):
    """Parse a strictly positive integer for timeout and polling options."""
    try:
        parsed = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be a positive integer") from error

    if parsed <= 0:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return parsed


def check(url, timeout):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return 200 <= resp.status < 400, f"HTTP {resp.status}"
    except urllib.error.HTTPError as e:
        return False, f"HTTP {e.code}"
    except (urllib.error.URLError, OSError) as e:
        return False, f"no response ({e})"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("--timeout", type=positive_int, default=5, help="HTTP timeout in seconds (positive integer)")
    parser.add_argument("--interval", type=positive_int, default=10, help="Polling interval in seconds (positive integer)")
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()

    while True:
        up, detail = check(args.url, args.timeout)
        print(f"{datetime.now():%F %T} {args.url} {'UP' if up else 'DOWN'} - {detail}", flush=True)
        if args.once:
            sys.exit(0 if up else 1)
        time.sleep(args.interval)
