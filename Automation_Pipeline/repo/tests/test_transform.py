from datetime import date

from api_data_pipeline.transform import transform_countries, transform_crypto_markets, transform_weather


def test_transform_countries_flattens_nested_api_payload() -> None:
    payload = [
        {
            "cca2": "IN",
            "cca3": "IND",
            "name": {"common": "India", "official": "Republic of India"},
            "region": "Asia",
            "subregion": "Southern Asia",
            "capital": ["New Delhi"],
            "population": 1380004385,
            "area": 3287590,
            "currencies": {"INR": {"name": "Indian rupee"}},
            "languages": {"eng": "English", "hin": "Hindi"},
        }
    ]

    records = transform_countries(payload)

    assert records[0]["cca3"] == "IND"
    assert records[0]["capital"] == "New Delhi"
    assert records[0]["currency_codes"] == ["INR"]
    assert records[0]["languages"] == ["English", "Hindi"]


def test_transform_crypto_markets_adds_snapshot_metadata() -> None:
    payload = [
        {
            "id": "bitcoin",
            "symbol": "btc",
            "name": "Bitcoin",
            "current_price": 65000,
            "market_cap": 1200000000000,
            "market_cap_rank": 1,
            "total_volume": 22000000000,
            "price_change_percentage_24h": 1.5,
        }
    ]

    records = transform_crypto_markets(payload, vs_currency="usd")

    assert records[0]["coin_id"] == "bitcoin"
    assert records[0]["symbol"] == "BTC"
    assert records[0]["vs_currency"] == "usd"
    assert records[0]["snapshot_at"].tzinfo is not None


def test_transform_weather_casts_observed_date() -> None:
    payload = [
        {
            "location_name": "Tokyo",
            "latitude": 35.6762,
            "longitude": 139.6503,
            "observed_on": "2026-05-01",
            "temperature_max_c": 23.5,
            "temperature_min_c": 15.2,
            "precipitation_mm": 0.4,
        }
    ]

    records = transform_weather(payload)

    assert records[0]["observed_on"] == date(2026, 5, 1)
    assert records[0]["loaded_at"].tzinfo is not None
