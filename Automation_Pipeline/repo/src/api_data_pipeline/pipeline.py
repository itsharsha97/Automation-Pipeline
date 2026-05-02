from __future__ import annotations

import logging
from collections.abc import Iterable

from api_data_pipeline.extractors import Extractor, build_extractors
from api_data_pipeline.loader import PostgresLoader, build_loader
from api_data_pipeline.settings import Settings
from api_data_pipeline.transform import transform_source

logger = logging.getLogger(__name__)


class ApiDataPipeline:
    def __init__(
        self,
        settings: Settings,
        loader: PostgresLoader | None = None,
        extractors: dict[str, Extractor] | None = None,
    ) -> None:
        self.settings = settings
        self.loader = loader or build_loader(settings.database_url)
        self.extractors = extractors or build_extractors(settings)

    def run(self, sources: Iterable[str] | None = None) -> int:
        selected_sources = list(sources or self.extractors.keys())
        self.loader.create_schema()
        run_id = self.loader.start_run()
        total_loaded = 0
        failed = False

        for source in selected_sources:
            extractor = self.extractors[source]
            try:
                logger.info("Extracting source=%s", source)
                payload = extractor.extract()
                extracted_count = len(payload) if hasattr(payload, "__len__") else 1
                records = transform_source(source, payload, vs_currency=self.settings.vs_currency)
                self.loader.save_raw_payload(run_id=run_id, source=source, payload=payload)
                loaded_count = self.loader.load(source=source, records=records)
                self.loader.log_source(
                    run_id=run_id,
                    source=source,
                    status="success",
                    records_extracted=extracted_count,
                    records_loaded=loaded_count,
                )
                total_loaded += loaded_count
                logger.info("Loaded source=%s records=%s", source, loaded_count)
            except Exception as exc:
                failed = True
                logger.exception("Pipeline source failed: %s", source)
                self.loader.log_source(
                    run_id=run_id,
                    source=source,
                    status="failed",
                    records_extracted=0,
                    records_loaded=0,
                    error_message=str(exc),
                )

        self.loader.finish_run(run_id=run_id, status="failed" if failed else "success")
        return total_loaded
