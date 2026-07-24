"""
Baixa e processa o dataset "Registro Aeronáutico Brasileiro" (RAB) da ANAC
para um JSONL pronto para indexação em RAG (1 aeronave = 1 chunk).

Arquivo grande (~23 MB) — processado em chunks para não sobrecarregar memória.

Uso:
    python scripts/process_rab.py
"""
import json

from common import BASE_DIR, download_raw, iter_anac_csv_chunks, write_jsonl

CSV_URL = "https://sistemas.anac.gov.br/dadosabertos/Aeronaves/RAB/dados_aeronaves.csv"
RAW_PATH = BASE_DIR / "datasets/aviation/anac/raw/aeronaves/dados_aeronaves.csv"
OUT_PATH = BASE_DIR / "datasets/aviation/anac/processed/aeronaves/aeronaves.jsonl"
CHUNKSIZE = 20_000


def first_proprietario_nome(raw_json: str) -> str:
    """PROPRIETARIOS vem como um array JSON serializado (pode ter mais de um dono)."""
    if not raw_json:
        return ""
    try:
        proprietarios = json.loads(raw_json)
    except (json.JSONDecodeError, TypeError):
        return ""
    if not proprietarios:
        return ""
    return proprietarios[0].get("NOME", "")


def row_to_text(row: dict) -> str:
    marca = row.get("MARCAS", "").strip()
    modelo = row.get("DS_MODELO", "").strip()
    fabricante = row.get("NM_FABRICANTE", "").strip()
    categoria_homologacao = row.get("DS_CATEGORIA_HOMOLOGACAO", "").strip()
    proposito = row.get("CF_OPERACIONAL", "").strip()
    proprietario = first_proprietario_nome(row.get("PROPRIETARIOS", ""))
    gravame = row.get("DS_GRAVAME", "").strip()
    ano = row.get("NR_ANO_FABRICACAO", "").strip()

    parts = []
    if marca:
        parts.append(f"Aeronave de marcas {marca}")
    if modelo or fabricante:
        parts.append(f"modelo {modelo} do fabricante {fabricante}".strip())
    if ano:
        parts.append(f"ano de fabricação {ano}")
    if categoria_homologacao:
        parts.append(f"categoria de homologação: {categoria_homologacao}")
    if proposito:
        parts.append(f"regulamento operacional: {proposito}")
    if proprietario:
        parts.append(f"proprietário: {proprietario}")
    if gravame:
        parts.append(f"situação do registro: {gravame}")

    return ", ".join(parts) + "." if parts else ""


def build_chunk(row: dict) -> dict:
    marca = row.get("MARCAS", "").strip()
    return {
        "id": f"aeronave_{marca}",
        "text": row_to_text(row),
        "metadata": {"categoria": "aeronaves", **{k: v for k, v in row.items() if v}},
    }


def generate_chunks():
    for df_chunk in iter_anac_csv_chunks(RAW_PATH, chunksize=CHUNKSIZE):
        for row in df_chunk.to_dict(orient="records"):
            yield build_chunk(row)


def main() -> None:
    if not RAW_PATH.exists():
        print(f"Baixando CSV de {CSV_URL} ...")
        download_raw(CSV_URL, RAW_PATH)
    else:
        print(f"Usando arquivo já baixado: {RAW_PATH}")

    n = write_jsonl(generate_chunks(), OUT_PATH)
    print(f"JSONL gerado em {OUT_PATH} ({n} chunks)")


if __name__ == "__main__":
    main()
