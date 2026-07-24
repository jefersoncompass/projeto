import argparse
import json
import math
import pickle
import json as json_module
from collections import defaultdict

import numpy as np

from rag.build_index import INDEX_DIR
from rag.database import connect
from rag.text import tokenize


class HybridSearcher:
    def __init__(self):
        with (INDEX_DIR / "chunks.jsonl").open(encoding="utf-8") as file:
            self.chunks = [json.loads(line) for line in file]
        with (INDEX_DIR / "bm25.pkl").open("rb") as file:
            self.bm25 = pickle.load(file)
        self.embeddings = np.load(INDEX_DIR / "embeddings.npy", mmap_mode="r")
        self.model_name = (INDEX_DIR / "embedding_model.txt").read_text(
            encoding="utf-8"
        ).strip()
        self._model = None

    def _allowed(self, chunk: dict, scopes: set[str]) -> bool:
        return (
            chunk["sensitivity"] == "publico"
            and bool(scopes.intersection(chunk["access_scopes"]))
        )

    def lexical(self, query: str, scopes: set[str], top_k: int) -> list[tuple[int, float]]:
        tokens = list(dict.fromkeys(tokenize(query)))
        if not tokens:
            return []
        fts_query = " OR ".join(f'"{token}"' for token in tokens)
        positions = {chunk["id"]: index for index, chunk in enumerate(self.chunks)}
        results = []
        with connect() as connection:
            rows = connection.execute(
                """
                SELECT c.chunk_id, bm25(chunks_fts) AS rank, d.access_scopes_json
                FROM chunks_fts
                JOIN chunks c ON c.chunk_id = chunks_fts.chunk_id
                JOIN documents d ON d.document_id = c.document_id
                WHERE chunks_fts MATCH ?
                  AND d.ingestion_status = 'approved'
                  AND d.sensitivity = 'publico'
                ORDER BY rank
                LIMIT ?
                """,
                (fts_query, top_k * 4),
            )
            for row in rows:
                allowed_scopes = set(json_module.loads(row["access_scopes_json"]))
                if scopes.intersection(allowed_scopes):
                    results.append((positions[row["chunk_id"]], -float(row["rank"])))
                if len(results) == top_k:
                    break
        return results

    def semantic(self, query: str, scopes: set[str], top_k: int) -> list[tuple[int, float]]:
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.model_name)
        vector = self._model.encode([query], normalize_embeddings=True)[0]
        similarities = np.asarray(self.embeddings @ vector)
        candidates = np.argpartition(similarities, -min(top_k * 4, len(similarities)))[
            -min(top_k * 4, len(similarities)):
        ]
        ordered = candidates[np.argsort(similarities[candidates])[::-1]]
        return [
            (int(index), float(similarities[index]))
            for index in ordered
            if self._allowed(self.chunks[int(index)], scopes)
        ][:top_k]

    def search(self, query: str, scopes: set[str] | None = None, top_k: int = 5) -> list[dict]:
        scopes = scopes or {"publico"}
        lexical = self.lexical(query, scopes, top_k)
        semantic = self.semantic(query, scopes, top_k)
        fused = defaultdict(float)
        origins = defaultdict(set)
        for origin, ranking in (("lexical", lexical), ("semantic", semantic)):
            for rank, (index, _) in enumerate(ranking, start=1):
                fused[index] += 1 / (60 + rank)
                origins[index].add(origin)
        ordered = sorted(fused, key=fused.get, reverse=True)[:top_k]
        return [
            {
                **self.chunks[index],
                "score_rrf": round(fused[index], 6),
                "retrievers": sorted(origins[index]),
                "citation": f"{self.chunks[index]['title']} [{self.chunks[index]['id']}]",
            }
            for index in ordered
        ]

    def answer(self, query: str, scopes: set[str] | None = None) -> dict:
        results = self.search(query, scopes)
        supported = [result for result in results if len(result["retrievers"]) == 2]
        if not supported:
            return {
                "answer": "Não encontrei evidência suficiente nas fontes autorizadas.",
                "citations": [],
                "results": results,
                "abstained": True,
            }
        best = supported[0]
        return {
            "answer": best["text"],
            "citations": [best["citation"]],
            "results": results,
            "abstained": False,
        }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("query")
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()
    print(
        json.dumps(
            HybridSearcher().search(args.query, top_k=args.top_k),
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
