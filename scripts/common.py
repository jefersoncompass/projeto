"""Helpers compartilhados pelos scripts de processamento de datasets da ANAC."""
import json
from pathlib import Path
from typing import Iterable, Iterator

import requests
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent


def download_raw(url: str, dest: Path, timeout: int = 60) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    dest.write_bytes(resp.content)


def detect_anac_encoding(csv_path: Path) -> str:
    """Os CSVs da ANAC vêm em dois formatos: utf-8 com BOM (Ocorrências, RAB) ou
    latin-1 sem BOM (Aeródromos). latin-1 nunca levanta UnicodeDecodeError — decodifica
    qualquer byte — então não dá pra usar try/except pra escolher; é preciso checar o BOM."""
    with csv_path.open("rb") as f:
        head = f.read(3)
    return "utf-8-sig" if head == b"\xef\xbb\xbf" else "latin-1"


def load_anac_csv(csv_path: Path, skiprows: int = 1, **read_csv_kwargs) -> pd.DataFrame:
    """A ANAC exporta CSVs separados por ';', com uma linha de metadado
    ("Atualizado em: ...") antes do cabeçalho real."""
    encoding = detect_anac_encoding(csv_path)
    kwargs = {"sep": ";", "skiprows": skiprows, "dtype": str, **read_csv_kwargs}
    return pd.read_csv(csv_path, encoding=encoding, **kwargs).fillna("")


def iter_anac_csv_chunks(
    csv_path: Path, chunksize: int, skiprows: int = 1, **read_csv_kwargs
) -> Iterator[pd.DataFrame]:
    """Versão em chunks de load_anac_csv, para arquivos grandes."""
    encoding = detect_anac_encoding(csv_path)
    kwargs = {"sep": ";", "skiprows": skiprows, "dtype": str, "chunksize": chunksize, **read_csv_kwargs}
    for chunk in pd.read_csv(csv_path, encoding=encoding, **kwargs):
        yield chunk.fillna("")


def write_jsonl(records: Iterable[dict], out_path: Path) -> int:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with out_path.open("w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
            count += 1
    return count
