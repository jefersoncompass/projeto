"""
Baixa e processa o dataset "Lista de Aeródromos de Uso Públicos" da ANAC
para um JSONL pronto para indexação em RAG (1 registro = 1 chunk).

Uso:
    python scripts/process_aerodromos.py
"""
from pathlib import Path

from common import BASE_DIR, download_raw, load_anac_csv, write_jsonl

CSV_URL = (
    "https://sistemas.anac.gov.br/dadosabertos/Aerodromos/"
    "Aer%C3%B3dromos%20P%C3%BAblicos/Lista%20de%20aer%C3%B3dromos%20p%C3%BAblicos/"
    "AerodromosPublicos.csv"
)
RAW_PATH = BASE_DIR / "datasets/aviation/anac/raw/aerodromos/AerodromosPublicos.csv"
OUT_PATH = BASE_DIR / "datasets/aviation/anac/processed/aerodromos/aerodromos.jsonl"


def row_to_text(row: dict) -> str:
    nome = row.get("Nome", "").strip()
    municipio = row.get("Município", "").strip()
    uf = row.get("UF", "").strip()
    icao = row.get("Código OACI", "").strip()
    ciad = row.get("CIAD", "").strip()
    op_dia = row.get("Operação Diurna", "").strip()
    op_noite = row.get("Operação Noturna", "").strip()
    situacao = row.get("Situação", "").strip()

    parts = []
    if nome:
        parts.append(f"Aeródromo {nome}")
    if municipio or uf:
        parts.append(f"localizado em {municipio}/{uf}".strip("/"))
    if icao:
        parts.append(f"código OACI {icao}")
    if ciad:
        parts.append(f"código CIAD {ciad}")
    if op_dia:
        parts.append(f"operação diurna: {op_dia}")
    if op_noite:
        parts.append(f"operação noturna: {op_noite}")
    if situacao:
        parts.append(f"situação: {situacao}")

    return ", ".join(parts) + "." if parts else ""


def build_chunk(idx: int, row: dict) -> dict:
    return {
        "id": f"aerodromo_{idx}",
        "text": row_to_text(row),
        "metadata": {"categoria": "aerodromos", **{k: v for k, v in row.items() if v}},
    }


def main() -> None:
    if not RAW_PATH.exists():
        print(f"Baixando CSV de {CSV_URL} ...")
        download_raw(CSV_URL, RAW_PATH)
    else:
        print(f"Usando arquivo já baixado: {RAW_PATH}")

    df = load_anac_csv(RAW_PATH)
    print(f"{len(df)} registros carregados. Colunas: {list(df.columns)}")

    chunks = (build_chunk(idx, row) for idx, row in enumerate(df.to_dict(orient="records")))
    n = write_jsonl(chunks, OUT_PATH)
    print(f"JSONL gerado em {OUT_PATH} ({n} chunks)")


if __name__ == "__main__":
    main()
