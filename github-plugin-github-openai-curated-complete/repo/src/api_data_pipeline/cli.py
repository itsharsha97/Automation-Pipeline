from __future__ import annotations

import logging
from typing import Annotated

import typer

from api_data_pipeline.pipeline import ApiDataPipeline
from api_data_pipeline.settings import Settings

app = typer.Typer(help="Extract public REST API data and load it into PostgreSQL.")


@app.command()
def run(
    source: Annotated[
        list[str] | None,
        typer.Option(
            "--source",
            "-s",
            help="Source to run. Repeat for multiple sources: countries, crypto, weather.",
        ),
    ] = None,
) -> None:
    settings = Settings()
    logging.basicConfig(
        level=settings.log_level.upper(),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    pipeline = ApiDataPipeline(settings=settings)
    loaded_count = pipeline.run(sources=source)
    typer.echo(f"Loaded {loaded_count} records into PostgreSQL.")
