#!/usr/bin/env python3
# Checks CPU, memory, disk and process count; logs an alert if a threshold is crossed.
import argparse
import logging
import time

import psutil

THRESHOLDS = {"cpu": 80, "memory": 80, "disk": 80}  # percent
PROCESS_LIMIT = 300

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler("system_health.log"), logging.StreamHandler()],
)


def check():
    usage = {
        "cpu": psutil.cpu_percent(interval=1),
        "memory": psutil.virtual_memory().percent,
        "disk": psutil.disk_usage("/").percent,
    }
    for name, value in usage.items():
        if value > THRESHOLDS[name]:
            logging.warning("ALERT %s at %.1f%% (limit %d%%)", name, value, THRESHOLDS[name])
        else:
            logging.info("%s ok: %.1f%%", name, value)

    procs = len(psutil.pids())
    if procs > PROCESS_LIMIT:
        logging.warning("ALERT %d processes running (limit %d)", procs, PROCESS_LIMIT)
    else:
        logging.info("processes ok: %d", procs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--interval", type=int, default=30)
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()

    while True:
        check()
        if args.once:
            break
        time.sleep(args.interval)