from __future__ import annotations

from dataclasses import dataclass

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


@dataclass(frozen=True)
class WeatherLocation:
    name: str
    latitude: float
    longitude: float


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    database_url: str = Field(
        default="postgresql+psycopg2://pipeline:pipeline@localhost:5432/api_data",
        alias="DATABASE_URL",
    )
    api_timeout_seconds: int = Field(default=20, alias="API_TIMEOUT_SECONDS")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    weather_locations: str = Field(
        default="London:51.5072:-0.1276,New York:40.7128:-74.0060,Tokyo:35.6762:139.6503",
        alias="WEATHER_LOCATIONS",
    )
    coin_ids: str = Field(default="bitcoin,ethereum,solana", alias="COIN_IDS")
    vs_currency: str = Field(default="usd", alias="VS_CURRENCY")

    def parsed_weather_locations(self) -> list[WeatherLocation]:
        locations: list[WeatherLocation] = []
        for raw_location in self.weather_locations.split(","):
            name, latitude, longitude = raw_location.strip().split(":")
            locations.append(WeatherLocation(name=name, latitude=float(latitude), longitude=float(longitude)))
        return locations

    def parsed_coin_ids(self) -> list[str]:
        return [coin_id.strip() for coin_id in self.coin_ids.split(",") if coin_id.strip()]
