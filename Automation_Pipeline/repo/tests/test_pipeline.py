from __future__ import annotations

from typing import Any

from api_data_pipeline.pipeline import ApiDataPipeline
from api_data_pipeline.settings import Settings


class FakeExtractor:
    source = "countries"

    def extract(self) -> list[dict[str, Any]]:
        return [
            {
                "cca2": "US",
                "cca3": "USA",
                "name": {"common": "United States", "official": "United States of America"},
                "region": "Americas",
                "subregion": "North America",
                "capital": ["Washington, D.C."],
                "population": 331002651,
                "area": 9372610,
                "currencies": {"USD": {"name": "United States dollar"}},
                "languages": {"eng": "English"},
            }
        ]


class FakeLoader:
    def __init__(self) -> None:
        self.loaded: list[tuple[str, int]] = []
        self.logs: list[dict[str, Any]] = []
        self.finished_status: str | None = None

    def create_schema(self) -> None:
        pass

    def start_run(self) -> int:
        return 100

    def finish_run(self, run_id: int, status: str) -> None:
        self.finished_status = status

    def save_raw_payload(self, run_id: int, source: str, payload: Any) -> None:
        pass

    def log_source(self, **kwargs: Any) -> None:
        self.logs.append(kwargs)

    def load(self, source: str, records: list[dict[str, Any]]) -> int:
        self.loaded.append((source, len(records)))
        return len(records)


def test_pipeline_runs_selected_source() -> None:
    loader = FakeLoader()
    pipeline = ApiDataPipeline(
        settings=Settings(),
        loader=loader,  # type: ignore[arg-type]
        extractors={"countries": FakeExtractor()},
    )

    loaded_count = pipeline.run(sources=["countries"])

    assert loaded_count == 1
    assert loader.loaded == [("countries", 1)]
    assert loader.logs[0]["status"] == "success"
    assert loader.finished_status == "success"
