"""Lightweight in-process metrics for universityAI RAG."""

from __future__ import annotations

from dataclasses import dataclass, field
from time import time
from typing import Any


@dataclass
class RagMetrics:
    ingest_calls: int = 0
    retrieve_calls: int = 0
    list_calls: int = 0
    delete_calls: int = 0
    no_context_hits: int = 0
    total_retrieve_ms: float = 0.0
    started_at_epoch: float = field(default_factory=time)

    def on_ingest(self) -> None:
        self.ingest_calls += 1

    def on_retrieve(self, elapsed_ms: float, no_context: bool) -> None:
        self.retrieve_calls += 1
        self.total_retrieve_ms += elapsed_ms
        if no_context:
            self.no_context_hits += 1

    def on_list(self) -> None:
        self.list_calls += 1

    def on_delete(self) -> None:
        self.delete_calls += 1

    def snapshot(self) -> dict[str, Any]:
        avg_ms = self.total_retrieve_ms / self.retrieve_calls if self.retrieve_calls else 0.0
        no_context_rate = self.no_context_hits / self.retrieve_calls if self.retrieve_calls else 0.0
        uptime_sec = time() - self.started_at_epoch
        return {
            "ingest_calls": self.ingest_calls,
            "retrieve_calls": self.retrieve_calls,
            "list_calls": self.list_calls,
            "delete_calls": self.delete_calls,
            "no_context_hits": self.no_context_hits,
            "no_context_rate": no_context_rate,
            "avg_retrieve_ms": avg_ms,
            "uptime_sec": uptime_sec,
        }
