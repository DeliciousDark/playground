from __future__ import annotations

import argparse

import requests

from .pipeline import OUTPUT_FILE, fetch_and_save_markets


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch active Polymarket markets into CSV.")
    parser.add_argument(
        "--output",
        default=str(OUTPUT_FILE),
        help="Output CSV path. Default: data/active_markets.csv",
    )
    args = parser.parse_args()

    try:
        df = fetch_and_save_markets(output_file=args.output)
        print(f"Saved {len(df)} active markets to {args.output}")
    except requests.RequestException as exc:
        raise SystemExit(f"Failed to fetch markets from Polymarket API: {exc}") from exc


if __name__ == "__main__":
    main()
