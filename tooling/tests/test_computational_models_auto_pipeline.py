import tempfile
import unittest
from pathlib import Path

from courses.computational_models.tools.auto_pipeline.material_analyzer import analyze_materials, to_dict
from courses.computational_models.tools.auto_pipeline.tool_spec_generator import generate_specs


SAMPLE_PDF_BYTES = b'''%PDF-1.4\n1 0 obj<< /Type /Catalog /Pages 2 0 R >>endobj\n2 0 obj<< /Type /Pages /Kids [3 0 R] /Count 1 >>endobj\n3 0 obj<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>endobj\n4 0 obj<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>endobj\n5 0 obj<< /Length 140 >>stream\nBT /F1 12 Tf 72 720 Td (Practice session: pumping lemma prove not regular language) Tj ET\nBT /F1 12 Tf 72 700 Td (Convert NFA to DFA with subset construction) Tj ET\nendstream endobj\nxref\n0 6\n0000000000 65535 f \n0000000010 00000 n \n0000000060 00000 n \n0000000117 00000 n \n0000000243 00000 n \n0000000313 00000 n \ntrailer<< /Root 1 0 R /Size 6 >>\nstartxref\n430\n%%EOF'''


class TestComputationalModelsAutoPipeline(unittest.TestCase):
    def test_analyze_and_generate_specs(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            docs = Path(td) / "docs"
            docs.mkdir(parents=True, exist_ok=True)
            (docs / "sheet.pdf").write_bytes(SAMPLE_PDF_BYTES)

            analysis = analyze_materials(docs)
            data = to_dict(analysis)
            specs = generate_specs(data)

            self.assertGreaterEqual(data["files_scanned"], 1)
            self.assertGreaterEqual(len(specs), 1)


if __name__ == "__main__":
    unittest.main()
