import tempfile
import unittest
from pathlib import Path

from rag.metrics.metrics import RagMetrics
from rag.service import RagService, ObservedRagService


class TestMetricsAndOps(unittest.TestCase):
    def test_metrics_snapshot(self) -> None:
        m = RagMetrics()
        m.on_ingest()
        m.on_retrieve(elapsed_ms=10.0, no_context=True)
        m.on_list()
        m.on_delete()
        snap = m.snapshot()
        self.assertEqual(snap["ingest_calls"], 1)
        self.assertEqual(snap["retrieve_calls"], 1)
        self.assertEqual(snap["no_context_hits"], 1)

    def test_observed_service_health_includes_metrics(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "rag/config").mkdir(parents=True, exist_ok=True)
            (root / "courses/operating_systems/docs").mkdir(parents=True, exist_ok=True)
            (root / "courses/computational_models/docs").mkdir(parents=True, exist_ok=True)
            (root / "courses/advanced_programming/docs").mkdir(parents=True, exist_ok=True)
            (root / "courses/regression/docs").mkdir(parents=True, exist_ok=True)

            (root / "rag/config/courses_map.yaml").write_text(
                """
courses:
  operating_systems:
    collection: operating_systems
    workspace: courses/operating_systems
  computational_models:
    collection: computational_models
    workspace: courses/computational_models
  advanced_programming:
    collection: advanced_programming
    workspace: courses/advanced_programming
  regression:
    collection: regression
    workspace: courses/regression
""".strip()+"\n",
                encoding="utf-8",
            )
            (root / "rag/config/rag_settings.yaml").write_text(
                """
rag:
  provider: chroma
  host: localhost
  port: 8008
  default_top_k: 5
  max_top_k: 10
ingestion:
  include_folders: [docs, notes]
  exclude_extensions: []
  chunk_size: 100
  chunk_overlap: 20
  min_chunk_size: 20
retrieval:
  score_threshold: 0.01
  return_sources: true
  return_metadata: true
behavior:
  fail_when_no_context: true
  no_context_message_hebrew: "No context found"
""".strip()+"\n",
                encoding="utf-8",
            )

            base = RagService(
                settings_path=root / "rag/config/rag_settings.yaml",
                courses_map_path=root / "rag/config/courses_map.yaml",
                project_root=root,
                persist_path=root / "rag/chroma_data",
            )
            svc = ObservedRagService(service=base)
            report = svc.health_check_rag()
            self.assertIn("metrics", report)
            self.assertIn("retrieve_calls", report["metrics"])


if __name__ == "__main__":
    unittest.main()
