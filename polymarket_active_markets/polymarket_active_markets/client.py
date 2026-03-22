from __future__ import annotations

import json
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


API_URL = "https://gamma-api.polymarket.com/markets"
PAGE_SIZE = 50


def build_session() -> requests.Session:
    session = requests.Session()
    session.headers.update(
        {
            "Accept": "application/json",
            "User-Agent": "polymarket-active-markets-demo/1.0",
        }
    )
    retry = Retry(
        total=3,
        connect=3,
        read=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )
    session.mount("https://", HTTPAdapter(max_retries=retry))
    return session


def parse_json_list(raw_value: Any) -> list[Any]:
    if isinstance(raw_value, list):
        return raw_value
    if raw_value is None:
        return []
    if isinstance(raw_value, str):
        text = raw_value.strip()
        if not text:
            return []
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            return []
        return parsed if isinstance(parsed, list) else []
    return []


def format_probability(market: dict[str, Any]) -> str:
    outcomes = parse_json_list(market.get("outcomes"))
    prices = parse_json_list(market.get("outcomePrices"))

    pairs: list[str] = []
    for outcome, price in zip(outcomes, prices):
        try:
            percentage = float(price) * 100
            pairs.append(f"{outcome}: {percentage:.1f}%")
        except (TypeError, ValueError):
            continue
    return " | ".join(pairs)


def fetch_active_markets(page_size: int = PAGE_SIZE) -> list[dict[str, Any]]:
    session = build_session()
    offset = 0
    all_markets: list[dict[str, Any]] = []

    while True:
        response = session.get(
            API_URL,
            params={
                "active": "true",
                "closed": "false",
                "limit": page_size,
                "offset": offset,
            },
            timeout=(10, 60),
        )
        response.raise_for_status()

        page = response.json()
        if not isinstance(page, list) or not page:
            break

        all_markets.extend(page)
        if len(page) < page_size:
            break
        offset += page_size

    return all_markets
