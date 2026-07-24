import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "config/document_catalog.json"


def load_catalog() -> dict[str, dict]:
    with CATALOG_PATH.open(encoding="utf-8") as file:
        documents = json.load(file)
    return {document["document_id"]: document for document in documents}


def _export_controlled(document: dict) -> bool:
    """Filtro 1 — sensibilidade de exportação.

    Retorna True se o documento estiver sob qualquer regime de controle
    (ITAR, EAR ou PNEMEM) e, portanto, NÃO deve entrar no sistema de busca.
    Este teste é executado antes de qualquer outro critério.
    """
    return (
        document.get("itar_controlled", False)
        or document.get("ear_controlled", False)
        or document.get("pnemem_controlled", False)
    )


def approved_documents(scopes: set[str]) -> list[dict]:
    """Retorna documentos elegíveis para indexação, na ordem correta dos filtros:

    1. Rejeita documentos sob controle de exportação (ITAR / EAR / PNEMEM).
    2. Rejeita documentos não aprovados ou fora dos escopos solicitados.

    A ordem é obrigatória: o filtro de sensibilidade deve operar dentro da
    própria fase de seleção, não como peneira aplicada sobre resultados já
    recuperados.
    """
    result = []
    for document in load_catalog().values():
        # Filtro 1: sensibilidade de exportação — para aqui se reprovar.
        if _export_controlled(document):
            continue
        # Filtro 2: aprovação e escopo.
        if (
            document["ingestion_status"] == "approved"
            and scopes.intersection(document["access_scopes"])
        ):
            result.append(document)
    return result
