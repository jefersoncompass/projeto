import json
import math
from pathlib import Path

from rag.catalog import ROOT
from rag.search import HybridSearcher
from rag.text import normalize

QUESTIONS_PATH = ROOT / "evaluation/questions.json"
REPORT_PATH = ROOT / "artifacts/evaluation_report.json"

# Quantil z para 95 % de confiança (bicaudal).
_Z95 = 1.95996398


def wilson_interval(successes: int, total: int, z: float = _Z95) -> dict:
    """Intervalo de Wilson para uma proporção binomial.

    Mais preciso que o intervalo normal (Wald) quando n é pequeno ou a
    proporção está próxima de 0 ou 1. Retorna um dicionário com:
      - percent:  estimativa pontual (0–100)
      - ci_low:   limite inferior do IC 95 % (0–100)
      - ci_high:  limite superior do IC 95 % (0–100)

    Quando total == 0 todos os valores são None.
    """
    if total == 0:
        return {"percent": None, "ci_low": None, "ci_high": None}

    p_hat = successes / total
    z2 = z * z
    denominator = 1 + z2 / total
    centre = (p_hat + z2 / (2 * total)) / denominator
    margin = (z / denominator) * math.sqrt(
        p_hat * (1 - p_hat) / total + z2 / (4 * total * total)
    )
    low = max(0.0, centre - margin)
    high = min(1.0, centre + margin)

    return {
        "percent": round(100 * p_hat, 2),
        "ci_low": round(100 * low, 2),
        "ci_high": round(100 * high, 2),
    }


# Limiar abaixo do qual o número de amostras é insuficiente para uma
# estimativa formal de qualidade (intervalo de confiança muito largo).
_SMALL_SAMPLE_THRESHOLD = 50

_SMALL_SAMPLE_WARNING = (
    "AVISO: conjunto de avaliação pequeno (n < {n}). "
    "Com {total} perguntas o intervalo de confiança real pode ser muito amplo — "
    "os números acima NÃO devem ser usados para prometer qualidade à Embraer. "
    "Para um baseline formal é necessário um conjunto de centenas de perguntas."
)


def main() -> None:
    questions = json.loads(QUESTIONS_PATH.read_text(encoding="utf-8"))
    searcher = HybridSearcher()
    rows = []
    retrieval_hits = answer_hits = citation_hits = unknown_hits = 0
    answerable_total = 0

    for question in questions:
        response = searcher.answer(question["question"])
        retrieved_ids = [item["id"] for item in response["results"][:5]]

        retrieval_ok = (
            any(item in retrieved_ids for item in question["expected_chunk_ids"])
            if question["answerable"]
            else True
        )
        normalized_answer = normalize(response["answer"])
        answer_ok = (
            all(normalize(term) in normalized_answer for term in question["expected_terms"])
            and not response["abstained"]
            if question["answerable"]
            else response["abstained"]
        )
        citation_ok = (
            bool(response["citations"])
            and any(item in response["citations"][0] for item in question["expected_chunk_ids"])
            if question["answerable"]
            else not response["citations"]
        )
        unknown_ok = response["abstained"] if not question["answerable"] else True

        if question["answerable"]:
            answerable_total += 1
            retrieval_hits += retrieval_ok
        answer_hits += answer_ok
        citation_hits += citation_ok
        if not question["answerable"]:
            unknown_hits += unknown_ok

        rows.append(
            {
                "id": question["id"],
                "question": question["question"],
                "retrieved_ids": retrieved_ids,
                "retrieval_ok": retrieval_ok,
                "answer_ok": answer_ok,
                "citation_ok": citation_ok,
                "unknown_ok": unknown_ok,
                "answer": response["answer"],
                "citations": response["citations"],
            }
        )

    total = len(questions)
    unknown_total = sum(not question["answerable"] for question in questions)

    metrics = {
        "retrieval_at_5":  wilson_interval(retrieval_hits, answerable_total),
        "answer_accuracy": wilson_interval(answer_hits, total),
        "citation_accuracy": wilson_interval(citation_hits, total),
        "unknown_handling": wilson_interval(unknown_hits, unknown_total),
    }

    # Aviso explícito quando a amostra é pequena demais para garantias formais.
    small_sample = total < _SMALL_SAMPLE_THRESHOLD
    warning = (
        _SMALL_SAMPLE_WARNING.format(n=_SMALL_SAMPLE_THRESHOLD, total=total)
        if small_sample
        else None
    )

    report = {
        "total_questions": total,
        "confidence_level": "95%",
        "ci_method": "Wilson",
        "small_sample_warning": warning,
        "metrics": metrics,
        "results": rows,
    }

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # Saída no terminal — métricas formatadas com IC.
    print("\n=== Métricas de avaliação (IC Wilson 95 %) ===\n")
    labels = {
        "retrieval_at_5":    "Retrieval@5         ",
        "answer_accuracy":   "Answer accuracy     ",
        "citation_accuracy": "Citation accuracy   ",
        "unknown_handling":  "Unknown handling    ",
    }
    for key, label in labels.items():
        m = metrics[key]
        if m["percent"] is None:
            print(f"  {label}  —  sem dados")
        else:
            print(
                f"  {label}  {m['percent']:6.1f} %"
                f"  (IC 95 %: {m['ci_low']:.1f} % – {m['ci_high']:.1f} %)"
            )

    if warning:
        print(f"\n  ⚠  {warning}\n")

    print(f"\nRelatório completo: {REPORT_PATH}")


if __name__ == "__main__":
    main()
