from __future__ import annotations

from sqlalchemy import (
    ARRAY,
    BigInteger,
    Date,
    DateTime,
    Float,
    Integer,
    MetaData,
    Numeric,
    String,
    Table,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.schema import Column

metadata = MetaData()

etl_runs = Table(
    "etl_runs",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("started_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
    Column("finished_at", DateTime(timezone=True)),
    Column("status", String(32), nullable=False),
)

api_extract_log = Table(
    "api_extract_log",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("run_id", Integer, nullable=False),
    Column("source", String(64), nullable=False),
    Column("status", String(32), nullable=False),
    Column("records_extracted", Integer, nullable=False, default=0),
    Column("records_loaded", Integer, nullable=False, default=0),
    Column("error_message", Text),
    Column("created_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
)

countries = Table(
    "countries",
    metadata,
    Column("cca3", String(3), primary_key=True),
    Column("cca2", String(2), nullable=False),
    Column("common_name", String(255), nullable=False),
    Column("official_name", String(500)),
    Column("region", String(128)),
    Column("subregion", String(128)),
    Column("capital", String(255)),
    Column("population", BigInteger),
    Column("area_sq_km", Float),
    Column("currency_codes", ARRAY(String)),
    Column("languages", ARRAY(String)),
    Column("updated_at", DateTime(timezone=True), nullable=False),
)

crypto_markets = Table(
    "crypto_markets",
    metadata,
    Column("coin_id", String(128), primary_key=True),
    Column("snapshot_at", DateTime(timezone=True), primary_key=True),
    Column("symbol", String(32)),
    Column("name", String(255)),
    Column("vs_currency", String(16), nullable=False),
    Column("current_price", Numeric),
    Column("market_cap", Numeric),
    Column("market_cap_rank", Integer),
    Column("total_volume", Numeric),
    Column("price_change_percentage_24h", Numeric),
)

weather_observations = Table(
    "weather_observations",
    metadata,
    Column("location_name", String(255), primary_key=True),
    Column("observed_on", Date, primary_key=True),
    Column("latitude", Float, nullable=False),
    Column("longitude", Float, nullable=False),
    Column("temperature_max_c", Float),
    Column("temperature_min_c", Float),
    Column("precipitation_mm", Float),
    Column("loaded_at", DateTime(timezone=True), nullable=False),
)

raw_api_payloads = Table(
    "raw_api_payloads",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("run_id", Integer, nullable=False),
    Column("source", String(64), nullable=False),
    Column("payload", JSONB, nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
)
