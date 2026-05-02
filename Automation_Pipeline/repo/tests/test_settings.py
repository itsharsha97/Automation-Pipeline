from api_data_pipeline.settings import Settings


def test_settings_parse_weather_locations() -> None:
    settings = Settings(WEATHER_LOCATIONS="Delhi:28.6139:77.2090,Mumbai:19.0760:72.8777")

    locations = settings.parsed_weather_locations()

    assert [location.name for location in locations] == ["Delhi", "Mumbai"]
    assert locations[0].latitude == 28.6139
    assert locations[1].longitude == 72.8777


def test_settings_parse_coin_ids() -> None:
    settings = Settings(COIN_IDS="bitcoin, ethereum,")

    assert settings.parsed_coin_ids() == ["bitcoin", "ethereum"]
