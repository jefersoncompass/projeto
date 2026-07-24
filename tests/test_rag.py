import math
import unittest

from rag.build_index import build_bm25
from rag.catalog import approved_documents, _export_controlled
from rag.database import connect
from rag.evaluate import wilson_interval
from rag.text import safe_rab_text, tokenize


class RagLaboratoryTests(unittest.TestCase):
    def test_catalog_only_returns_approved_documents_in_scope(self):
        documents = approved_documents({"publico"})
        self.assertEqual(3, len(documents))
        self.assertTrue(all(item["ingestion_status"] == "approved" for item in documents))

    def test_catalog_denies_unknown_scope(self):
        self.assertEqual([], approved_documents({"restrito"}))

    def test_rab_embedding_text_removes_personal_fields(self):
        metadata = {
            "MARCAS": "PPABC",
            "DS_MODELO": "X1",
            "PROPRIETARIOS": '[{"NOME":"Pessoa Teste","DOCUMENTO":"123"}]',
        }
        text = safe_rab_text(metadata)
        self.assertIn("PPABC", text)
        self.assertNotIn("Pessoa Teste", text)
        self.assertNotIn("123", text)

    def test_tokenization_preserves_technical_codes(self):
        self.assertEqual(["aerodromo", "sbrb", "flt", "09"], tokenize("Aeródromo SBRB FLT-09"))

    def test_bm25_builds_posting_lists(self):
        index = build_bm25([{"text": "código SBRB"}, {"text": "aeronave PPACL"}])
        self.assertEqual([(0, 1)], index["postings"]["sbrb"])
        self.assertEqual(2, index["document_count"])

    def test_database_contains_only_approved_documents(self):
        with connect() as connection:
            rows = connection.execute(
                "SELECT ingestion_status, sensitivity FROM documents"
            ).fetchall()
        self.assertEqual(3, len(rows))
        self.assertTrue(
            all(row["ingestion_status"] == "approved" for row in rows)
        )

    # --- Filtro 1: controles de exportação ---

    def test_export_controlled_blocks_itar_document(self):
        """Documento com itar_controlled=True deve ser bloqueado pelo filtro 1."""
        doc = {
            "document_id": "manual_itar",
            "ingestion_status": "approved",
            "access_scopes": ["publico"],
            "itar_controlled": True,
            "ear_controlled": False,
            "pnemem_controlled": False,
        }
        self.assertTrue(_export_controlled(doc))

    def test_export_controlled_blocks_ear_document(self):
        doc = {
            "document_id": "manual_ear",
            "ingestion_status": "approved",
            "access_scopes": ["publico"],
            "itar_controlled": False,
            "ear_controlled": True,
            "pnemem_controlled": False,
        }
        self.assertTrue(_export_controlled(doc))

    def test_export_controlled_blocks_pnemem_document(self):
        doc = {
            "document_id": "manual_pnemem",
            "ingestion_status": "approved",
            "access_scopes": ["publico"],
            "itar_controlled": False,
            "ear_controlled": False,
            "pnemem_controlled": True,
        }
        self.assertTrue(_export_controlled(doc))

    def test_export_controlled_passes_clean_document(self):
        """Documento sem nenhum controle de exportação deve passar o filtro 1."""
        doc = {
            "document_id": "manual_publico",
            "ingestion_status": "approved",
            "access_scopes": ["publico"],
            "itar_controlled": False,
            "ear_controlled": False,
            "pnemem_controlled": False,
        }
        self.assertFalse(_export_controlled(doc))

    def test_export_controlled_defaults_to_false_when_fields_missing(self):
        """Campos ausentes devem ser tratados como False (não controlado)."""
        self.assertFalse(_export_controlled({"document_id": "sem_campos"}))

    # --- Intervalo de confiança de Wilson ---

    def test_wilson_interval_all_correct(self):
        result = wilson_interval(10, 10)
        self.assertEqual(100.0, result["percent"])
        # IC deve ser [~69.2, 100.0] — ci_low claramente abaixo de 100
        self.assertLess(result["ci_low"], 100.0)
        self.assertEqual(100.0, result["ci_high"])

    def test_wilson_interval_none_correct(self):
        result = wilson_interval(0, 10)
        self.assertEqual(0.0, result["percent"])
        self.assertEqual(0.0, result["ci_low"])
        self.assertGreater(result["ci_high"], 0.0)

    def test_wilson_interval_zero_total_returns_none(self):
        result = wilson_interval(0, 0)
        self.assertIsNone(result["percent"])
        self.assertIsNone(result["ci_low"])
        self.assertIsNone(result["ci_high"])

    def test_wilson_interval_ci_contains_point_estimate(self):
        result = wilson_interval(15, 20)
        self.assertLessEqual(result["ci_low"], result["percent"])
        self.assertGreaterEqual(result["ci_high"], result["percent"])

    def test_wilson_interval_width_decreases_with_larger_n(self):
        """IC mais estreito com amostra maior."""
        small = wilson_interval(8, 10)
        large = wilson_interval(800, 1000)
        width_small = small["ci_high"] - small["ci_low"]
        width_large = large["ci_high"] - large["ci_low"]
        self.assertGreater(width_small, width_large)


if __name__ == "__main__":
    unittest.main()
