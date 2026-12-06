
import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer
from sentence_transformers.util import cos_sim

from src.reranker import RerankingRetriever
from src.retriever import EMBEDDING_MODEL

BASE_DIR = Path(__file__).resolve().parents[1]
GOLDEN_PATH = BASE_DIR / "goldens" / "retriever_goldens.json"

BATCH_SIZE = 15
FETCH_K = 10
TOP_K = 5
RELEVANCE_THRESHOLD = 0.45


def calculate_metrics(ideal_answer, contexts, model):
    claims = [s.strip() for s in ideal_answer.split(".") if s.strip()]

    if not claims or not contexts:
        return {
            "Recall Proxy": 0.0,
            "Precision Proxy": 0.0,
            "MRR": 0.0,
            "NDCG@5": 0.0,
        }

    claim_embeddings = model.encode(
        claims, convert_to_tensor=True, normalize_embeddings=True
    )
    context_embeddings = model.encode(
        contexts, convert_to_tensor=True, normalize_embeddings=True
    )

    similarities = cos_sim(claim_embeddings, context_embeddings).cpu().numpy()

    claim_relevance = similarities.max(axis=1) >= RELEVANCE_THRESHOLD
    chunk_relevance = (similarities.max(axis=0) >= RELEVANCE_THRESHOLD).astype(int)

    recall = float(claim_relevance.mean())
    precision = float(chunk_relevance.mean())

    relevant_ranks = np.where(chunk_relevance == 1)[0]
    mrr = 1.0 / (relevant_ranks[0] + 1) if len(relevant_ranks) else 0.0

    gains = chunk_relevance[:TOP_K]
    discounts = np.log2(np.arange(2, len(gains) + 2))
    dcg = float(np.sum(gains / discounts))

    ideal_gains = np.sort(chunk_relevance)[::-1][:TOP_K]
    ideal_discounts = np.log2(np.arange(2, len(ideal_gains) + 2))
    idcg = float(np.sum(ideal_gains / ideal_discounts))

    ndcg = dcg / idcg if idcg else 0.0

    return {
        "Recall Proxy": recall,
        "Precision Proxy": precision,
        "MRR": mrr,
        "NDCG@5": ndcg,
    }


def print_metrics(name, scores):
    print(f"\n{name}")
    for metric, score in scores.items():
        print(f"{metric}: {score:.4f}")


def run():
    with open(GOLDEN_PATH, encoding="utf-8") as f:
        goldens = json.load(f)

    if not goldens:
        raise ValueError("Golden dataset is empty.")

    selected_goldens = goldens

    retriever = RerankingRetriever(fetch_k=FETCH_K, top_k=TOP_K)
    embedding_model = SentenceTransformer(EMBEDDING_MODEL)

    all_results = {"Baseline": [], "Reranker": []}

    for i, golden in enumerate(selected_goldens, 1):
        query = golden["query"]

        candidates = retriever.store.similarity_search(query, k=FETCH_K)

        baseline_docs = candidates[:TOP_K]
        reranked_docs = retriever.rerank(query, candidates)

        baseline_context = [doc.page_content for doc in baseline_docs]
        reranked_context = [doc.page_content for doc in reranked_docs]

        baseline_scores = calculate_metrics(
            golden["ideal_answer"], baseline_context, embedding_model
        )
        reranker_scores = calculate_metrics(
            golden["ideal_answer"], reranked_context, embedding_model
        )

        all_results["Baseline"].append(baseline_scores)
        all_results["Reranker"].append(reranker_scores)

        print(f"\n{'=' * 55}")
        print(f"Query {i}: {query}")
        print(f"Candidates fetched: {len(candidates)}")

        print_metrics("BASELINE", baseline_scores)
        print_metrics("RERANKER", reranker_scores)

    print(f"\n{'=' * 55}")
    print("OVERALL COMPARISON")

    for system, results in all_results.items():
        print(f"\n{system}")

        for metric in results[0]:
            average = np.mean([result[metric] for result in results])
            print(f"{metric}: {average:.4f}")

    print("\n--- RERANKER IMPROVEMENT ---")

    for metric in all_results["Baseline"][0]:
        baseline_avg = np.mean([r[metric] for r in all_results["Baseline"]])
        reranker_avg = np.mean([r[metric] for r in all_results["Reranker"]])
        difference = reranker_avg - baseline_avg

        print(f"{metric}: {difference:+.4f}")


if __name__ == "__main__":
    run()
