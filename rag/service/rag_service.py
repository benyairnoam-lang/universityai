"""Shared RAG service implementation for universityAI.

This module provides:
- PDF ingestion (parse -> chunk -> summarize -> embed -> upsert)
- course-scoped retrieval
- source listing and deletion
- health check
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from typing import Any

import chromadb
from chromadb.api.models.Collection import Collection
from pypdf import PdfReader
import yaml

VALID_DOC_TYPES = {"lecture", "practice"}
EMBEDDING_DIM = 256


class RagServiceError(Exception):
    """Base exception for RAG service errors."""


class ValidationError(RagServiceError):
    """Raised on invalid tool input."""


@dataclass(frozen=True)
class RagSettings:
    provider: str
    host: str
    port: int
    default_top_k: int
    max_top_k: int
    include_folders: list[str]
    exclude_extensions: list[str]
    chunk_size: int
    chunk_overlap: int
    min_chunk_size: int
    score_threshold: float
    return_sources: bool
    return_metadata: bool
    fail_when_no_context: bool
    no_context_message_hebrew: str


def _load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_settings(config_path: str | Path) -> RagSettings:
    config = _load_yaml(Path(config_path))
    rag = config.get("rag", {})
    ingestion = config.get("ingestion", {})
    retrieval = config.get("retrieval", {})
    behavior = config.get("behavior", {})

    return RagSettings(
        provider=str(rag.get("provider", "chroma")),
        host=str(rag.get("host", "localhost")),
        port=int(rag.get("port", 8008)),
        default_top_k=int(rag.get("default_top_k", 5)),
        max_top_k=int(rag.get("max_top_k", 10)),
        include_folders=list(ingestion.get("include_folders", ["docs", "notes"])),
        exclude_extensions=list(ingestion.get("exclude_extensions", [])),
        chunk_size=int(ingestion.get("chunk_size", 700)),
        chunk_overlap=int(ingestion.get("chunk_overlap", 120)),
        min_chunk_size=int(ingestion.get("min_chunk_size", 120)),
        score_threshold=float(retrieval.get("score_threshold", 0.15)),
        return_sources=bool(retrieval.get("return_sources", True)),
        return_metadata=bool(retrieval.get("return_metadata", True)),
        fail_when_no_context=bool(behavior.get("fail_when_no_context", True)),
        no_context_message_hebrew=str(
            behavior.get(
                "no_context_message_hebrew",
                "No matching context found in available course materials.",
            )
        ),
    )


def load_courses_map(courses_map_path: str | Path) -> dict[str, dict[str, str]]:
    config = _load_yaml(Path(courses_map_path))
    courses = config.get("courses", {})
    if not isinstance(courses, dict) or not courses:
        raise ValidationError("courses_map.yaml does not contain valid courses mapping")
    normalized: dict[str, dict[str, str]] = {}
    for course_id, payload in courses.items():
        if not isinstance(payload, dict):
            raise ValidationError(f"invalid mapping payload for {course_id}")
        collection = payload.get("collection")
        workspace = payload.get("workspace")
        if not isinstance(collection, str) or not collection:
            raise ValidationError(f"missing collection for {course_id}")
        if not isinstance(workspace, str) or not workspace:
            raise ValidationError(f"missing workspace for {course_id}")
        normalized[course_id] = {
            "collection": collection,
            "workspace": workspace,
        }
    return normalized


def _text_to_embedding(text: str, dim: int = EMBEDDING_DIM) -> list[float]:
    """Deterministic local embedding to avoid external model dependencies.

    This is intentionally simple for local-first pipeline stability.
    """
    vec = [0.0] * dim
    for token in text.lower().split():
        h = int(sha256(token.encode("utf-8")).hexdigest(), 16)
        idx = h % dim
        vec[idx] += 1.0
    norm = sum(v * v for v in vec) ** 0.5
    if norm > 0:
        vec = [v / norm for v in vec]
    return vec


def _stable_chunk_id(course_id: str, doc_type: str, source_file: str, page: int, text: str) -> str:
    material = f"{course_id}|{doc_type}|{source_file}|{page}|{text.strip()}"
    return sha256(material.encode("utf-8")).hexdigest()


def _split_text(text: str, chunk_size: int, overlap: int, min_chunk_size: int) -> list[str]:
    clean = " ".join(text.split())
    if not clean:
        return []
    chunks: list[str] = []
    start = 0
    n = len(clean)
    while start < n:
        end = min(n, start + chunk_size)
        piece = clean[start:end].strip()
        if len(piece) >= min_chunk_size:
            chunks.append(piece)
        if end >= n:
            break
        start = max(start + 1, end - overlap)
    if not chunks and len(clean) > 0:
        chunks.append(clean)
    return chunks




def _normalize_pdf_text(text: str) -> str:
    """Normalize noisy PDF text, with basic Hebrew/RTL cleanup."""
    if not text:
        return ""

    t = text.replace(" ", " ")
    t = t.replace("‏", "").replace("‎", "")
    t = t.replace("﻿", "")

    # Remove most mathematical style unicode letters that commonly appear as PDF extraction noise.
    t = "".join(ch for ch in t if not (0x1D400 <= ord(ch) <= 0x1D7FF))

    # If the line is mostly Hebrew and appears reversed, flip token order.
    lines = []
    for raw_line in t.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        heb = sum(1 for c in line if "֐" <= c <= "׿")
        latin = sum(1 for c in line if ("a" <= c.lower() <= "z"))
        tokens = line.split()
        if heb > latin and len(tokens) >= 3:
            line = " ".join(tokens[::-1])
        lines.append(line)

    out = "\n".join(lines)
    out = " ".join(out.split())
    return out

def _summary_for_chunk(chunk_text: str, max_words: int = 28) -> str:
    words = chunk_text.split()
    if len(words) <= max_words:
        return chunk_text
    return " ".join(words[:max_words]) + " ..."


class RagService:
    """Shared RAG service backed by Chroma."""

    def __init__(
        self,
        *,
        settings_path: str | Path = "rag/config/rag_settings.yaml",
        courses_map_path: str | Path = "rag/config/courses_map.yaml",
        project_root: str | Path = ".",
        persist_path: str | Path = "rag/chroma_data",
    ) -> None:
        self.project_root = Path(project_root).resolve()
        self.settings = load_settings(Path(settings_path))
        self.courses_map = load_courses_map(Path(courses_map_path))
        self.persist_path = Path(persist_path)
        self.client = chromadb.PersistentClient(path=str(self.persist_path))

    def _require_course_id(self, course_id: Any) -> str:
        if not isinstance(course_id, str) or course_id not in self.courses_map:
            raise ValidationError("invalid course_id")
        return course_id

    def _normalize_doc_type(self, doc_type: Any, required: bool = False) -> str | None:
        if doc_type is None:
            if required:
                raise ValidationError("doc_type is required")
            return None
        if not isinstance(doc_type, str) or doc_type not in VALID_DOC_TYPES:
            raise ValidationError("doc_type must be lecture or practice")
        return doc_type

    def _normalize_top_k(self, top_k: Any) -> int:
        if top_k is None:
            return self.settings.default_top_k
        if not isinstance(top_k, int) or top_k < 1:
            raise ValidationError("top_k must be a positive integer")
        return min(top_k, self.settings.max_top_k)

    def _collection(self, course_id: str) -> Collection:
        collection_name = self.courses_map[course_id]["collection"]
        return self.client.get_or_create_collection(name=collection_name)

    def _resolve_workspace(self, course_id: str) -> Path:
        rel = self.courses_map[course_id]["workspace"]
        return (self.project_root / rel).resolve()

    def ingest_course_pdf(self, payload: dict[str, Any]) -> dict[str, Any]:
        course_id = self._require_course_id(payload.get("course_id"))
        doc_type = self._normalize_doc_type(payload.get("doc_type"), required=True)
        file_path_raw = payload.get("file_path")
        force_reingest = bool(payload.get("force_reingest", False))

        if not isinstance(file_path_raw, str) or not file_path_raw.strip():
            raise ValidationError("file_path is required")
        file_path = Path(file_path_raw).resolve()
        if file_path.suffix.lower() != ".pdf":
            raise ValidationError("only PDF files are supported")
        if not file_path.exists():
            raise ValidationError("file_path does not exist")

        workspace = self._resolve_workspace(course_id)
        # enforce workspace-local ingestion
        if workspace not in file_path.parents and file_path != workspace:
            raise ValidationError("file_path must be inside the course workspace")

        reader = PdfReader(str(file_path))
        chunks_added = 0
        documents: list[str] = []
        embeddings: list[list[float]] = []
        metadatas: list[dict[str, Any]] = []
        ids: list[str] = []

        now = datetime.now(timezone.utc).isoformat()
        chunk_size = self.settings.chunk_size if doc_type == "lecture" else max(240, self.settings.chunk_size // 2)
        overlap = self.settings.chunk_overlap if doc_type == "lecture" else max(40, self.settings.chunk_overlap // 2)

        source_file = str(file_path.relative_to(self.project_root))
        for page_idx, page in enumerate(reader.pages, start=1):
            page_text = _normalize_pdf_text(page.extract_text() or "")
            for chunk_text in _split_text(
                page_text,
                chunk_size=chunk_size,
                overlap=overlap,
                min_chunk_size=self.settings.min_chunk_size,
            ):
                chunk_id = _stable_chunk_id(course_id, doc_type, source_file, page_idx, chunk_text)
                chunk_summary = _summary_for_chunk(chunk_text)

                if force_reingest:
                    try:
                        self._collection(course_id).delete(ids=[chunk_id])
                    except Exception:
                        pass

                documents.append(chunk_text)
                embeddings.append(_text_to_embedding(f"{chunk_summary}\n{chunk_text}"))
                ids.append(chunk_id)
                metadatas.append(
                    {
                        "course_id": course_id,
                        "doc_type": doc_type,
                        "source_file": source_file,
                        "page_number": page_idx,
                        "chunk_summary": chunk_summary,
                        "ingested_at": now,
                    }
                )
                chunks_added += 1

        if documents:
            self._collection(course_id).upsert(
                ids=ids,
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
            )

        return {
            "status": "ok",
            "course_id": course_id,
            "doc_type": doc_type,
            "source_file": source_file,
            "pages": len(reader.pages),
            "chunks_added": chunks_added,
        }

    def ask_course_rag(self, payload: dict[str, Any]) -> dict[str, Any]:
        course_id = self._require_course_id(payload.get("course_id"))
        question = payload.get("question")
        if not isinstance(question, str) or len(question.strip()) < 3:
            raise ValidationError("question must contain at least 3 characters")
        question = question.strip()
        top_k = self._normalize_top_k(payload.get("top_k"))
        doc_type = self._normalize_doc_type(payload.get("doc_type"))

        where = {"doc_type": doc_type} if doc_type else None
        query_embedding = _text_to_embedding(question)
        result = self._collection(course_id).query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where,
            include=["documents", "metadatas", "distances"],
        )

        docs = (result.get("documents") or [[]])[0]
        metas = (result.get("metadatas") or [[]])[0]
        distances = (result.get("distances") or [[]])[0]
        ids = (result.get("ids") or [[]])[0]

        chunks: list[dict[str, Any]] = []
        for idx, doc in enumerate(docs):
            if idx >= len(metas) or idx >= len(distances) or idx >= len(ids):
                continue
            distance = float(distances[idx])
            score = 1.0 / (1.0 + max(distance, 0.0))
            if score < self.settings.score_threshold:
                continue
            md = metas[idx] or {}
            chunks.append(
                {
                    "chunk_id": ids[idx],
                    "chunk_text": doc,
                    "chunk_summary": md.get("chunk_summary", _summary_for_chunk(doc)),
                    "score": score,
                    "metadata": {
                        "course_id": md.get("course_id", course_id),
                        "doc_type": md.get("doc_type", doc_type or "lecture"),
                        "source_file": md.get("source_file", "unknown"),
                        "page_number": int(md.get("page_number", 1)),
                        "section": md.get("section", ""),
                        "ingested_at": md.get("ingested_at", ""),
                    },
                }
            )

        sources: list[dict[str, Any]] = []
        seen = set()
        for chunk in chunks:
            src = chunk["metadata"]["source_file"]
            page = chunk["metadata"]["page_number"]
            key = (src, page)
            if key in seen:
                continue
            seen.add(key)
            sources.append({"source_file": src, "page_number": page})

        no_context = len(chunks) == 0
        message = (
            self.settings.no_context_message_hebrew
            if no_context
            else "Relevant course context retrieved successfully."
        )

        response: dict[str, Any] = {
            "course_id": course_id,
            "question": question,
            "top_k": top_k,
            "chunks": chunks,
            "sources": sources if self.settings.return_sources else [],
            "no_context": no_context,
            "message": message,
        }
        if doc_type:
            response["doc_type"] = doc_type
        return response

    def list_course_sources(self, payload: dict[str, Any]) -> dict[str, Any]:
        course_id = self._require_course_id(payload.get("course_id"))
        doc_type = self._normalize_doc_type(payload.get("doc_type"))
        limit = payload.get("limit", 100)
        if not isinstance(limit, int) or not (1 <= limit <= 500):
            raise ValidationError("limit must be an integer between 1 and 500")

        where = {"doc_type": doc_type} if doc_type else None
        data = self._collection(course_id).get(where=where, include=["metadatas"], limit=limit)
        metadatas = data.get("metadatas") or []
        ids = data.get("ids") or []

        sources = []
        for idx, md in enumerate(metadatas):
            md = md or {}
            sources.append(
                {
                    "source_id": ids[idx] if idx < len(ids) else "",
                    "source_file": md.get("source_file", "unknown"),
                    "doc_type": md.get("doc_type", "unknown"),
                    "page_number": int(md.get("page_number", 1)),
                    "ingested_at": md.get("ingested_at", ""),
                }
            )

        return {
            "course_id": course_id,
            "doc_type": doc_type,
            "limit": limit,
            "sources": sources,
        }

    def delete_course_source(self, payload: dict[str, Any]) -> dict[str, Any]:
        course_id = self._require_course_id(payload.get("course_id"))
        source_id = payload.get("source_id")
        confirm = payload.get("confirm")
        if not isinstance(source_id, str) or not source_id.strip():
            raise ValidationError("source_id is required")
        if confirm is not True:
            raise ValidationError("confirm=true is required for delete_course_source")

        self._collection(course_id).delete(ids=[source_id])
        return {
            "status": "ok",
            "course_id": course_id,
            "source_id": source_id,
            "deleted": True,
        }

    def health_check_rag(self) -> dict[str, Any]:
        courses = list(self.courses_map.keys())
        collections = [self.courses_map[c]["collection"] for c in courses]
        for coll in collections:
            self.client.get_or_create_collection(name=coll)
        return {
            "status": "ok",
            "service": "universityai-rag",
            "courses": courses,
            "collections": collections,
            "provider": self.settings.provider,
        }
