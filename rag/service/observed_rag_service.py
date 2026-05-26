"""Observed RAG service wrapper with metrics."""

from __future__ import annotations

from time import perf_counter
from typing import Any

from rag.metrics.metrics import RagMetrics
from rag.service.rag_service import RagService


class ObservedRagService:
    def __init__(self, service: RagService | None = None) -> None:
        self.service = service or RagService()
        self.metrics = RagMetrics()

    def ingest_course_pdf(self, payload: dict[str, Any]) -> dict[str, Any]:
        self.metrics.on_ingest()
        return self.service.ingest_course_pdf(payload)

    def ask_course_rag(self, payload: dict[str, Any]) -> dict[str, Any]:
        start = perf_counter()
        result = self.service.ask_course_rag(payload)
        elapsed_ms = (perf_counter() - start) * 1000.0
        self.metrics.on_retrieve(elapsed_ms=elapsed_ms, no_context=bool(result.get("no_context", False)))
        return result

    def list_course_sources(self, payload: dict[str, Any]) -> dict[str, Any]:
        self.metrics.on_list()
        return self.service.list_course_sources(payload)

    def delete_course_source(self, payload: dict[str, Any]) -> dict[str, Any]:
        self.metrics.on_delete()
        return self.service.delete_course_source(payload)

    def health_check_rag(self) -> dict[str, Any]:
        base = self.service.health_check_rag()
        base["metrics"] = self.metrics.snapshot()
        return base
