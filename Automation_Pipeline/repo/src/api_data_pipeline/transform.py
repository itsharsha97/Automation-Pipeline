from __future__ import annotations

from datetime import date, datetime, timezone
from typing import Any


def transform_countries(payload: list[dict[str, Any]]) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for country in payload:
        name = country.get("name") or {}
        currencies = country.get("currencies") or {}
        languages = country.get("languages") or {}
        records.append(
            {
                "cca2": country.get("cca2"),
                "cca3": country.get("cca3"),
                "common_name": name.get("common"),
                "official_name": name.get("official"),
                "region": country.get("region"),
                "subregion": country.get("subregion"),
                "capital": _first(country.get("capital")),
                "population": country.get("population"),
                "area_sq_km": country.get("area"),
                "currency_codes": sorted(currencies.keys()),
                "languages": sorted(languages.values()),
                "updated_at": _utc_now(),
            }
        )
    return [record for record in records if record["cca3"]]


def transform_crypto_markets(payload: list[dict[str, Any]], vs_currency: str) -> list[dict[str, Any]]:
    snapshot_at = _utc_now()
    return [
        {
            "coin_id": coin.get("id"),
            "symbol": _upper_or_none(coin.get("symbol")),
            "name": coin.get("name"),
            "vs_currency": vs_currency,
            "current_price": coin.get("current_price"),
            "market_cap": coin.get("market_cap"),
            "market_cap_rank": coin.get("market_cap_rank"),
            "total_volume": coin.get("total_volume"),
            "price_change_percentage_24h": coin.get("price_change_percentage_24h"),
            "snapshot_at": snapshot_at,
        }
        for coin in payload
        if coin.get("id")
    ]


def transform_weather(payload: list[dict[str, Any]]) -> list[dict[str, Any]]:
    loaded_at = _utc_now()
    return [
        {
            "location_name": row["location_name"],
            "latitude": row["latitude"],
            "longitude": row["longitude"],
            "observed_on": date.fromisoformat(row["observed_on"]),
            "temperature_max_c": row["temperature_max_c"],
            "temperature_min_c": row["temperature_min_c"],
            "precipitation_mm": row["precipitation_mm"],
            "loaded_at": loaded_at,
        }
        for row in payload
    ]


def transform_source(source: str, payload: Any, vs_currency: str) -> list[dict[str, Any]]:
    if source == "countries":
        return transform_countries(payload)
    if source == "crypto":
        return transform_crypto_markets(payload, vs_currency=vs_currency)
    if source == "weather":
        return transform_weather(payload)
    raise ValueError(f"Unsupported source: {source}")


def _first(values: list[Any] | None) -> Any:
    return values[0] if values else None


def _upper_or_none(value: str | None) -> str | None:
    return value.upper() if value else None


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)
