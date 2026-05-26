"""OpenClaw-facing RAG tool wrappers with course access guards."""

from __future__ import annotations

from base64 import b64decode
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from rag.service import RagService, ValidationError


@dataclass(frozen=True)
class AgentScope:
    agent_name: str
    course_id: str


AGENT_SCOPES = {
    "operating-systems-lecturer": AgentScope("operating-systems-lecturer", "operating_systems"),
    "computational-models-lecturer": AgentScope("computational-models-lecturer", "computational_models"),
    "advanced-programming-lecturer": AgentScope("advanced-programming-lecturer", "advanced_programming"),
    "regression-lecturer": AgentScope("regression-lecturer", "regression"),
}


class AuthorizationError(Exception):
    """Raised when an agent attempts to access another course scope."""


class OpenClawRagTools:
    def __init__(
        self,
        *,
        project_root: str | Path = ".",
        settings_path: str | Path = "rag/config/rag_settings.yaml",
        courses_map_path: str | Path = "rag/config/courses_map.yaml",
        persist_path: str | Path = "rag/chroma_data",
    ) -> None:
        self.project_root = Path(project_root).resolve()
        self.service = RagService(
            project_root=project_root,
            settings_path=settings_path,
            courses_map_path=courses_map_path,
            persist_path=persist_path,
        )

    def _enforce_scope(self, agent_name: str, payload: dict[str, Any]) -> dict[str, Any]:
        scope = AGENT_SCOPES.get(agent_name)
        if scope is None:
            raise AuthorizationError("unknown agent scope")
        payload_course = payload.get("course_id")
        if payload_course is None:
            payload["course_id"] = scope.course_id
            return payload
        if payload_course != scope.course_id:
            raise AuthorizationError("agent cannot access another course scope")
        return payload

    def ingest_course_pdf(self, agent_name: str, payload: dict[str, Any]) -> dict[str, Any]:
        payload = self._enforce_scope(agent_name, dict(payload))
        return self.service.ingest_course_pdf(payload)

    def upload_and_ingest_pdf(self, agent_name: str, payload: dict[str, Any]) -> dict[str, Any]:
        """Dashboard-friendly upload flow.

        Supported payload options:
        1. {"doc_type": "lecture|practice", "uploaded_file_path": "<path>"}
        2. {"doc_type": "lecture|practice", "file_name": "x.pdf", "file_content_base64": "..."}
        """
        payload = self._enforce_scope(agent_name, dict(payload))
        course_id = payload["course_id"]
        doc_type = payload.get("doc_type")
        if doc_type not in {"lecture", "practice"}:
            raise ValidationError("doc_type must be lecture or practice")

        workspace_rel = self.service.courses_map[course_id]["workspace"]
        docs_dir = (self.project_root / workspace_rel / "docs").resolve()
        docs_dir.mkdir(parents=True, exist_ok=True)

        uploaded_file_path = payload.get("uploaded_file_path")
        if isinstance(uploaded_file_path, str) and uploaded_file_path.strip():
            src = Path(uploaded_file_path).resolve()
            if src.suffix.lower() != ".pdf":
                raise ValidationError("uploaded file must be PDF")
            if not src.exists():
                raise ValidationError("uploaded_file_path does not exist")
            dst = docs_dir / src.name
            dst.write_bytes(src.read_bytes())
            return self.service.ingest_course_pdf(
                {
                    "course_id": course_id,
                    "doc_type": doc_type,
                    "file_path": str(dst),
                }
            )

        file_name = payload.get("file_name")
        file_content_base64 = payload.get("file_content_base64")
        if not isinstance(file_name, str) or not file_name.lower().endswith(".pdf"):
            raise ValidationError("file_name must end with .pdf")
        if not isinstance(file_content_base64, str) or not file_content_base64.strip():
            raise ValidationError("file_content_base64 is required")

        try:
            raw = b64decode(file_content_base64, validate=True)
        except Exception as exc:
            raise ValidationError("invalid base64 content") from exc

        dst = docs_dir / Path(file_name).name
        dst.write_bytes(raw)
        return self.service.ingest_course_pdf(
            {
                "course_id": course_id,
                "doc_type": doc_type,
                "file_path": str(dst),
            }
        )

    def ask_course_rag(self, agent_name: str, payload: dict[str, Any]) -> dict[str, Any]:
        payload = self._enforce_scope(agent_name, dict(payload))
        return self.service.ask_course_rag(payload)

    def list_course_sources(self, agent_name: str, payload: dict[str, Any]) -> dict[str, Any]:
        payload = self._enforce_scope(agent_name, dict(payload))
        return self.service.list_course_sources(payload)

    def delete_course_source(self, agent_name: str, payload: dict[str, Any]) -> dict[str, Any]:
        payload = self._enforce_scope(agent_name, dict(payload))
        return self.service.delete_course_source(payload)

    def health_check_rag(self, agent_name: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        _ = AGENT_SCOPES.get(agent_name)
        if _ is None:
            raise AuthorizationError("unknown agent scope")
        return self.service.health_check_rag()


def tool_registry() -> dict[str, Any]:
    """Registry adapter for OpenClaw-style runtime binding."""
    tools = OpenClawRagTools()
    return {
        "ingest_course_pdf": tools.ingest_course_pdf,
        "upload_and_ingest_pdf": tools.upload_and_ingest_pdf,
        "ask_course_rag": tools.ask_course_rag,
        "list_course_sources": tools.list_course_sources,
        "delete_course_source": tools.delete_course_source,
        "health_check_rag": tools.health_check_rag,
    }


__all__ = [
    "OpenClawRagTools",
    "AuthorizationError",
    "ValidationError",
    "tool_registry",
]
