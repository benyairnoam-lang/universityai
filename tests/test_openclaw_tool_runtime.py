import tempfile
import unittest
from pathlib import Path

from rag.tools.openclaw_rag_tools import OpenClawRagTools, AuthorizationError
from rag.tools.openclaw_course_tools import OpenClawCourseTools


SAMPLE_PDF_BYTES = b'''%PDF-1.4\n1 0 obj<< /Type /Catalog /Pages 2 0 R >>endobj\n2 0 obj<< /Type /Pages /Kids [3 0 R] /Count 1 >>endobj\n3 0 obj<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>endobj\n4 0 obj<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>endobj\n5 0 obj<< /Length 90 >>stream\nBT /F1 12 Tf 72 720 Td (Operating systems scheduling and quantum) Tj ET\nendstream endobj\nxref\n0 6\n0000000000 65535 f \n0000000010 00000 n \n0000000060 00000 n \n0000000117 00000 n \n0000000243 00000 n \n0000000313 00000 n \ntrailer<< /Root 1 0 R /Size 6 >>\nstartxref\n430\n%%EOF'''


class TestOpenClawRuntime(unittest.TestCase):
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
""".strip()
            + "\n",
            encoding="utf-8",
        )

        self.pdf_path = root / "courses/operating_systems/docs/os.pdf"
        self.pdf_path.write_bytes(SAMPLE_PDF_BYTES)

        self.rag_tools = OpenClawRagTools(
            project_root=root,
            settings_path=root / "rag/config/rag_settings.yaml",
            courses_map_path=root / "rag/config/courses_map.yaml",
            persist_path=root / "rag/chroma_data",
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_scope_guard(self) -> None:
        with self.assertRaises(AuthorizationError):
            self.rag_tools.ask_course_rag(
                "operating-systems-lecturer",
                {"course_id": "regression", "question": "test"},
            )

    def test_ingest_and_query_via_agent(self) -> None:
        self.rag_tools.ingest_course_pdf(
            "operating-systems-lecturer",
            {
                "doc_type": "lecture",
                "file_path": str(self.pdf_path),
            },
        )
        result = self.rag_tools.ask_course_rag(
            "operating-systems-lecturer",
            {"question": "what is quantum"},
        )
        self.assertFalse(result["no_context"])

    def test_upload_and_ingest_with_uploaded_path(self) -> None:
        upload_src = self.pdf_path
        out = self.rag_tools.upload_and_ingest_pdf(
            "operating-systems-lecturer",
            {
                "doc_type": "practice",
                "uploaded_file_path": str(upload_src),
            },
        )
        self.assertEqual(out["status"], "ok")
        self.assertGreater(out["chunks_added"], 0)

    def test_domain_tool_guard(self) -> None:
        tools = OpenClawCourseTools()
        with self.assertRaises(AuthorizationError):
            tools.run_domain_tool(
                "operating-systems-lecturer",
                "regression_calculator",
                {"x": [1, 2], "y": [2, 4]},
            )


if __name__ == "__main__":
    unittest.main()
