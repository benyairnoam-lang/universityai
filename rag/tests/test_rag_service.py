import tempfile
import unittest
from pathlib import Path

from rag.service import RagService, ValidationError
from rag.service.rag_service import _normalize_pdf_text


SAMPLE_PDF_BYTES = b'''%PDF-1.4\n1 0 obj<< /Type /Catalog /Pages 2 0 R >>endobj\n2 0 obj<< /Type /Pages /Kids [3 0 R] /Count 1 >>endobj\n3 0 obj<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>endobj\n4 0 obj<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>endobj\n5 0 obj<< /Length 170 >>stream\nBT /F1 12 Tf 72 720 Td (Round Robin scheduling uses a fixed quantum and preemption.) Tj ET\nBT /F1 12 Tf 72 700 Td (Practice exercise: compute waiting time for P1 P2 P3.) Tj ET\nendstream endobj\nxref\n0 6\n0000000000 65535 f \n0000000010 00000 n \n0000000060 00000 n \n0000000117 00000 n \n0000000243 00000 n \n0000000313 00000 n \ntrailer<< /Root 1 0 R /Size 6 >>\nstartxref\n430\n%%EOF'''


class TestRagService(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)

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
""".strip()
            + "\n",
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
  exclude_extensions: [.png, .jpg]
  chunk_size: 120
  chunk_overlap: 20
  min_chunk_size: 20
retrieval:
  score_threshold: 0.01
  return_sources: true
  return_metadata: true
behavior:
  fail_when_no_context: true
  no_context_message_hebrew: "No context found"
""".strip()
            + "\n",
            encoding="utf-8",
        )

        sample_pdf = root / "courses/operating_systems/docs/rr_intro.pdf"
        sample_pdf.write_bytes(SAMPLE_PDF_BYTES)

        self.root = root
        self.sample_pdf = sample_pdf
        self.service = RagService(
            settings_path=root / "rag/config/rag_settings.yaml",
            courses_map_path=root / "rag/config/courses_map.yaml",
            project_root=root,
            persist_path=root / "rag/chroma_data",
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_health_check(self) -> None:
        health = self.service.health_check_rag()
        self.assertEqual(health["status"], "ok")
        self.assertIn("operating_systems", health["courses"])

    def test_ingest_and_ask(self) -> None:
        ingest = self.service.ingest_course_pdf(
            {
                "course_id": "operating_systems",
                "doc_type": "lecture",
                "file_path": str(self.sample_pdf),
            }
        )
        self.assertEqual(ingest["status"], "ok")
        self.assertGreater(ingest["chunks_added"], 0)

        result = self.service.ask_course_rag(
            {
                "course_id": "operating_systems",
                "question": "What is round robin quantum?",
                "top_k": 3,
            }
        )
        self.assertFalse(result["no_context"])
        self.assertGreater(len(result["chunks"]), 0)
        self.assertGreater(len(result["sources"]), 0)

    def test_list_and_delete_source(self) -> None:
        self.service.ingest_course_pdf(
            {
                "course_id": "operating_systems",
                "doc_type": "practice",
                "file_path": str(self.sample_pdf),
            }
        )
        listed = self.service.list_course_sources({"course_id": "operating_systems", "limit": 50})
        self.assertGreater(len(listed["sources"]), 0)

        source_id = listed["sources"][0]["source_id"]
        deleted = self.service.delete_course_source(
            {
                "course_id": "operating_systems",
                "source_id": source_id,
                "confirm": True,
            }
        )
        self.assertTrue(deleted["deleted"])

    def test_rejects_invalid_paths(self) -> None:
        outside_pdf = self.root / "outside.pdf"
        outside_pdf.write_bytes(SAMPLE_PDF_BYTES)
        with self.assertRaises(ValidationError):
            self.service.ingest_course_pdf(
                {
                    "course_id": "operating_systems",
                    "doc_type": "lecture",
                    "file_path": str(outside_pdf),
                }
            )

    def test_no_context_for_empty_collection(self) -> None:
        result = self.service.ask_course_rag(
            {
                "course_id": "regression",
                "question": "Explain p-value",
            }
        )
        self.assertTrue(result["no_context"])

    def test_pdf_text_normalization_hebrew(self) -> None:
        noisy = "\u200fאבג דהו זחט\nComputational Models\n) חוקינה תמל"
        out = _normalize_pdf_text(noisy)
        self.assertNotIn("\u200f", out)
        self.assertIn("Computational Models", out)


if __name__ == "__main__":
    unittest.main()
