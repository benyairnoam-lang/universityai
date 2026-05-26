"""Health report helpers for ops scripts."""

from __future__ import annotations

from typing import Any

from rag.service.observed_rag_service import ObservedRagService


def build_health_report(service: ObservedRagService | None = None) -> dict[str, Any]:
    svc = service or ObservedRagService()
    return svc.health_check_rag()
