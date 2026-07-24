"""
Baixa e processa o dataset "Ocorrências Aeronáuticas" da ANAC para um JSONL
pronto para indexação em RAG (1 ocorrência = 1 chunk).

Uso:
    python scripts/process_ocorrencias.py
"""
from common import BASE_DIR, download_raw, load_anac_csv, write_jsonl

CSV_URL = (
    "https://sistemas.anac.gov.br/dadosabertos/Seguranca%20Operacional/"
    "Ocorrencia/V_OCORRENCIA_AMPLA.csv"
)
RAW_PATH = BASE_DIR / "datasets/aviation/anac/raw/seguranca_operacional/V_OCORRENCIA_AMPLA.csv"
OUT_PATH = BASE_DIR / "datasets/aviation/anac/processed/seguranca_operacional/ocorrencias.jsonl"


def row_to_text(row: dict) -> str:
    classificacao = row.get("Classificacao_da_Ocorrencia", "").strip()
    data = row.get("Data_da_Ocorrencia", "").strip()
    municipio = row.get("Municipio", "").strip()
    uf = row.get("UF", "").strip()
    tipo = row.get("Descricao_do_Tipo", "").strip()
    matricula = row.get("Matricula", "").strip()
    modelo = row.get("Modelo", "").strip()
    fabricante = row.get("Nome_do_Fabricante", "").strip()
    operador = row.get("Operador", "").strip()
    fase = row.get("Fase_da_Operacao", "").strip()
    danos = row.get("Danos_a_Aeronave", "").strip()
    historico = row.get("Historico", "").strip()

    parts = []
    if classificacao:
        parts.append(classificacao)
    if data:
        parts.append(f"em {data}")
    if municipio or uf:
        parts.append(f"em {municipio}/{uf}".strip("/"))
    if tipo:
        parts.append(f"tipo: {tipo}")
    if matricula:
        parts.append(f"aeronave {matricula} ({modelo}, {fabricante})".replace("(, )", "").strip())
    if operador:
        parts.append(f"operador: {operador}")
    if fase:
        parts.append(f"fase da operação: {fase}")
    if danos:
        parts.append(f"danos à aeronave: {danos}")

    summary = ", ".join(p for p in parts if p)
    if historico:
        return f"{summary}. Histórico: {historico}"
    return summary + "." if summary else ""


def build_chunk(row: dict) -> dict:
    numero = row.get("Numero_da_Ocorrencia", "").strip()
    return {
        "id": f"ocorrencia_{numero}",
        "text": row_to_text(row),
        "metadata": {"categoria": "seguranca_operacional", **{k: v for k, v in row.items() if v}},
    }


def main() -> None:
    if not RAW_PATH.exists():
        print(f"Baixando CSV de {CSV_URL} ...")
        download_raw(CSV_URL, RAW_PATH)
    else:
        print(f"Usando arquivo já baixado: {RAW_PATH}")

    df = load_anac_csv(RAW_PATH)
    print(f"{len(df)} registros carregados. Colunas: {list(df.columns)}")

    chunks = (build_chunk(row) for row in df.to_dict(orient="records"))
    n = write_jsonl(chunks, OUT_PATH)
    print(f"JSONL gerado em {OUT_PATH} ({n} chunks)")


if __name__ == "__main__":
    main()
