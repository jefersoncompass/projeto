import re
import unicodedata

TOKEN_RE = re.compile(r"[a-z0-9]+")


def normalize(value: str) -> str:
    decomposed = unicodedata.normalize("NFKD", value.casefold())
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def tokenize(value: str) -> list[str]:
    return TOKEN_RE.findall(normalize(value))


def safe_rab_text(metadata: dict) -> str:
    """Produz texto útil sem enviar nomes/documentos de proprietários ao embedding."""
    fields = [
        ("Aeronave de marcas", metadata.get("MARCAS")),
        ("modelo", metadata.get("DS_MODELO")),
        ("fabricante", metadata.get("NM_FABRICANTE")),
        ("ano de fabricação", metadata.get("NR_ANO_FABRICACAO")),
        ("categoria de homologação", metadata.get("DS_CATEGORIA_HOMOLOGACAO")),
        ("regulamento operacional", metadata.get("CF_OPERACIONAL")),
        ("tipo de operação", metadata.get("TP_OPERACAO")),
        ("situação do registro", metadata.get("DS_GRAVAME")),
    ]
    return ", ".join(f"{label} {value}" for label, value in fields if value) + "."
