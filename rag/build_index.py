import argparse
import json
import math
import pickle
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from rag.catalog import ROOT, approved_documents
from rag.database import connect, replace_corpus
from rag.text import safe_rab_text, tokenize

INDEX_DIR = ROOT / "artifacts/index"


def load_chunks() -> list[dict]:
    chunks = []
    seen_ids = Counter()
    for document in approved_documents({"publico"}):
        source = ROOT / document["source_path"]
        with source.open(encoding="utf-8") as file:
            for line in file:
                raw = json.loads(line)
                seen_ids[raw["id"]] += 1
                chunk_id = (
                    raw["id"]
                    if seen_ids[raw["id"]] == 1
                    else f"{raw['id']}#{seen_ids[raw['id']]}"
                )
                text = (
                    safe_rab_text(raw["metadata"])
                    if document["document_id"] == "anac_rab"
                    else raw["text"]
                )
                chunks.append(
                    {
                        "id": chunk_id,
                        "text": text,
                        "document_id": document["document_id"],
                        "title": document["title"],
                        "sensitivity": document["sensitivity"],
                        "access_scopes": document["access_scopes"],
                    }
                )
    return chunks


def build_bm25(chunks: list[dict]) -> dict:
    postings = defaultdict(list)
    lengths = []
    for index, chunk in enumerate(chunks):
        counts = Counter(tokenize(chunk["text"]))
        lengths.append(sum(counts.values()))
        for token, frequency in counts.items():
            postings[token].append((index, frequency))
    return {
        "postings": dict(postings),
        "lengths": lengths,
        "average_length": sum(lengths) / max(len(lengths), 1),
        "document_count": len(chunks),
    }


def build_embeddings(chunks: list[dict], model_name: str, batch_size: int) -> None:
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as error:
        raise SystemExit(
            "Instale as dependências com: pip install -r requirements.txt"
        ) from error
    model = SentenceTransformer(model_name)
    embeddings = model.encode(
        [chunk["text"] for chunk in chunks],
        batch_size=batch_size,
        normalize_embeddings=True,
        show_progress_bar=True,
    )
    np.save(INDEX_DIR / "embeddings.npy", np.asarray(embeddings, dtype=np.float32))
    (INDEX_DIR / "embedding_model.txt").write_text(model_name, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--model", default="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    )
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--lexical-only", action="store_true")
    args = parser.parse_args()

    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    documents = approved_documents({"publico"})
    chunks = load_chunks()
    with connect() as connection:
        replace_corpus(connection, documents, chunks)
    with (INDEX_DIR / "chunks.jsonl").open("w", encoding="utf-8", newline="\n") as file:
        for chunk in chunks:
            file.write(json.dumps(chunk, ensure_ascii=False) + "\n")
    with (INDEX_DIR / "bm25.pkl").open("wb") as file:
        pickle.dump(build_bm25(chunks), file, protocol=pickle.HIGHEST_PROTOCOL)
    if not args.lexical_only:
        build_embeddings(chunks, args.model, args.batch_size)
    print(f"Banco e índice criados com {len(chunks)} registros em {INDEX_DIR}.")


if __name__ == "__main__":
    main()
