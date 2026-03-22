from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from .client import fetch_active_markets, format_probability


OUTPUT_DIR = Path("data")
OUTPUT_FILE = OUTPUT_DIR / "active_markets.csv"


def markets_to_dataframe(markets: list[dict[str, Any]]) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for market in markets:
        slug = market.get("slug") or ""
        rows.append(
            {
                "market_name": market.get("question") or market.get("title") or "",
                "probability": format_probability(market),
                "volume": market.get("volume") or market.get("volumeNum") or 0,
                "liquidity": market.get("liquidity") or market.get("liquidityNum") or 0,
                "category": market.get("category") or "Uncategorized",
                "end_date": market.get("endDate") or "",
                "market_url": f"https://polymarket.com/event/{slug}" if slug else "",
            }
        )

    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(
            columns=[
                "market_name",
                "probability",
                "volume",
                "liquidity",
                "category",
                "end_date",
                "market_url",
            ]
        )

    df["volume"] = pd.to_numeric(df["volume"], errors="coerce").fillna(0.0)
    df["liquidity"] = pd.to_numeric(df["liquidity"], errors="coerce").fillna(0.0)
    df["end_date"] = pd.to_datetime(df["end_date"], errors="coerce")
    return df.sort_values(by="volume", ascending=False).reset_index(drop=True)


def save_csv(df: pd.DataFrame, output_file: Path | str = OUTPUT_FILE) -> Path:
    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_file, index=False)
    return output_file


def fetch_and_save_markets(output_file: Path | str = OUTPUT_FILE) -> pd.DataFrame:
    markets = fetch_active_markets()
    df = markets_to_dataframe(markets)
    save_csv(df, output_file)
    return df
