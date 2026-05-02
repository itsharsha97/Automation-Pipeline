from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import create_engine, update
from sqlalchemy.dialects.postgresql import insert

from api_data_pipeline import models


class PostgresLoader:
    def __init__(self, database_url: str) -> None:
        self.engine = create_engine(database_url, pool_pre_ping=True)

    def create_schema(self) -> None:
        models.metadata.create_all(self.engine)

    def start_run(self) -> int:
        with self.engine.begin() as connection:
            result = connection.execute(
                insert(models.etl_runs)
                .values(status="running", started_at=datetime.now(timezone.utc))
                .returning(models.etl_runs.c.id)
            )
            return int(result.scalar_one())

    def finish_run(self, run_id: int, status: str) -> None:
        with self.engine.begin() as connection:
            connection.execute(
                update(models.etl_runs)
                .where(models.etl_runs.c.id == run_id)
                .values(status=status, finished_at=datetime.now(timezone.utc))
            )

    def save_raw_payload(self, run_id: int, source: str, payload: Any) -> None:
        with self.engine.begin() as connection:
            connection.execute(
                insert(models.raw_api_payloads).values(run_id=run_id, source=source, payload=payload)
            )

    def log_source(
        self,
        run_id: int,
        source: str,
        status: str,
        records_extracted: int,
        records_loaded: int,
        error_message: str | None = None,
    ) -> None:
        with self.engine.begin() as connection:
            connection.execute(
                insert(models.api_extract_log).values(
                    run_id=run_id,
                    source=source,
                    status=status,
                    records_extracted=records_extracted,
                    records_loaded=records_loaded,
                    error_message=error_message,
                )
            )

    def load(self, source: str, records: Sequence[dict[str, Any]]) -> int:
        if not records:
            return 0
        if source == "countries":
            self._upsert(models.countries, records, index_elements=["cca3"])
        elif source == "crypto":
            self._upsert(models.crypto_markets, records, index_elements=["coin_id", "snapshot_at"])
        elif source == "weather":
            self._upsert(
                models.weather_observations,
                records,
                index_elements=["location_name", "observed_on"],
            )
        else:
            raise ValueError(f"Unsupported source: {source}")
        return len(records)

    def _upsert(self, table: Any, records: Sequence[dict[str, Any]], index_elements: list[str]) -> None:
        statement = insert(table).values(list(records))
        excluded_updates = {
            column.name: getattr(statement.excluded, column.name)
            for column in table.columns
            if column.name not in index_elements
        }
        statement = statement.on_conflict_do_update(
            index_elements=index_elements,
            set_=excluded_updates,
        )
        with self.engine.begin() as connection:
            connection.execute(statement)


def build_loader(database_url: str) -> PostgresLoader:
    return PostgresLoader(database_url=database_url)
