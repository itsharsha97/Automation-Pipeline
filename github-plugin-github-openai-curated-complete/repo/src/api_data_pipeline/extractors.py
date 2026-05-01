from __future__ import annotations

from typing import Any, Protocol

from api_data_pipeline.api import RestClient
from api_data_pipeline.settings import Settings, WeatherLocation


class Extractor(Protocol):
    source: str

    def extract(self) -> Any:
        ...


class CountriesExtractor:
    source = "countries"

    def __init__(self, client: RestClient) -> None:
        self.client = client

    def extract(self) -> list[dict[str, Any]]:
        fields = "cca2,cca3,name,region,subregion,population,area,capital,currencies,languages"
        return self.client.get_json("https://restcountries.com/v3.1/all", params={"fields": fields})


class CoinGeckoMarketExtractor:
    source = "crypto"

    def __init__(self, client: RestClient, settings: Settings) -> None:
        self.client = client
        self.settings = settings

    def extract(self) -> list[dict[str, Any]]:
        params = {
            "vs_currency": self.settings.vs_currency,
            "ids": ",".join(self.settings.parsed_coin_ids()),
            "order": "market_cap_desc",
            "per_page": 250,
            "page": 1,
            "sparkline": "false",
        }
        return self.client.get_json("https://api.coingecko.com/api/v3/coins/markets", params=params)


class OpenMeteoWeatherExtractor:
    source = "weather"

    def __init__(self, client: RestClient, settings: Settings) -> None:
        self.client = client
        self.settings = settings

    def extract(self) -> list[dict[str, Any]]:
        observations: list[dict[str, Any]] = []
        for location in self.settings.parsed_weather_locations():
            observations.extend(self._extract_location(location))
        return observations

    def _extract_location(self, location: WeatherLocation) -> list[dict[str, Any]]:
        params = {
            "latitude": location.latitude,
            "longitude": location.longitude,
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
            "timezone": "UTC",
            "forecast_days": 1,
        }
        payload = self.client.get_json("https://api.open-meteo.com/v1/forecast", params=params)
        daily = payload["daily"]
        rows: list[dict[str, Any]] = []
        for index, observed_on in enumerate(daily["time"]):
            rows.append(
                {
                    "location_name": location.name,
                    "latitude": location.latitude,
                    "longitude": location.longitude,
                    "observed_on": observed_on,
                    "temperature_max_c": daily["temperature_2m_max"][index],
                    "temperature_min_c": daily["temperature_2m_min"][index],
                    "precipitation_mm": daily["precipitation_sum"][index],
                }
            )
        return rows


def build_extractors(settings: Settings) -> dict[str, Extractor]:
    client = RestClient(timeout_seconds=settings.api_timeout_seconds)
    extractors: list[Extractor] = [
        CountriesExtractor(client),
        CoinGeckoMarketExtractor(client, settings),
        OpenMeteoWeatherExtractor(client, settings),
    ]
    return {extractor.source: extractor for extractor in extractors}
