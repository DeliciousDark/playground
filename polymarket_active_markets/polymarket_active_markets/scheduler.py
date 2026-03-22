from __future__ import annotations

import argparse
import time
from datetime import datetime

import requests

from .pipeline import OUTPUT_FILE, fetch_and_save_markets


def run_scheduler(interval_minutes: int, output_path: str) -> None:
    interval_seconds = max(interval_minutes, 1) * 60
    print(
        f"Starting scheduler. Refreshing active markets every {interval_minutes} minute(s) "
        f"into {output_path}"
    )

    while True:
        started_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            df = fetch_and_save_markets(output_file=output_path)
            print(f"[{started_at}] Saved {len(df)} active markets")
        except requests.RequestException as exc:
            print(f"[{started_at}] Refresh failed: {exc}")
        time.sleep(interval_seconds)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run a simple scheduler that refreshes Polymarket data periodically."
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=15,
        help="Refresh interval in minutes. Default: 15",
    )
    parser.add_argument(
        "--output",
        default=str(OUTPUT_FILE),
        help="Output CSV path. Default: data/active_markets.csv",
    )
    args = parser.parse_args()

    run_scheduler(interval_minutes=args.interval, output_path=args.output)


if __name__ == "__main__":
    main()
