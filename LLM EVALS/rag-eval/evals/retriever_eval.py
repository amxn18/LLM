# python -m evals.retriever_eval
import os
import json
from pathlib import Path
from statistics import mean
import time

from dotenv import load_dotenv
from deepeval import evaluate
from deepeval.test_case import LLMTestCase
from deepeval.metrics import ContextualRecallMetric, ContextualPrecisionMetric
from deepeval.models import LiteLLMModel

from src.retriever import build_retriever, EMBEDDING_MODEL, CHUNK_SIZE, CHUNK_OVERLAP, RETRIEVER_K

BASE_DIR = Path(__file__).resolve().parents[1]
GOLDEN_PATH = BASE_DIR / "goldens" / "retriever_goldens.json"

load_dotenv(BASE_DIR / ".env")

JUDGE_MODEL_NAME = "groq/openai/gpt-oss-120b"
JUDGE_MODEL = LiteLLMModel(model=JUDGE_MODEL_NAME, api_key=os.getenv("GROQ_API_KEY"), temperature=0)

THRESHOLD = 0.7


def run(retriever):
    with open(GOLDEN_PATH, encoding="utf-8") as f:
        goldens = json.load(f)

    if not goldens:
        raise ValueError("Golden dataset is empty.")

    test_cases = []

    for g in goldens[:3]:
        retrieved = retriever.invoke(g["query"])
        context = [doc.page_content for doc in retrieved]

        print(f"\nQuery: {g['query']} | Retrieved: {len(context)}")

        test_cases.append(LLMTestCase(
            input=g["query"],
            actual_output="Retriever-only evaluation.",
            expected_output=g["ideal_answer"],
            retrieval_context=context,
        ))

    metrics = [
        ContextualRecallMetric(threshold=THRESHOLD, model=JUDGE_MODEL, include_reason=True),
        ContextualPrecisionMetric(threshold=THRESHOLD, model=JUDGE_MODEL, include_reason=True),
    ]

    result = evaluate(
        test_cases=test_cases,
        metrics=metrics,
        hyperparameters={
            "retriever": "base",
            "embedding_model": EMBEDDING_MODEL,
            "chunk_size": CHUNK_SIZE,
            "chunk_overlap": CHUNK_OVERLAP,
            "top_k": RETRIEVER_K,
            "judge_model": JUDGE_MODEL_NAME,
            "golden_set": str(GOLDEN_PATH),
        },
    )

    scores = {"Contextual Recall": [], "Contextual Precision": []}

    for i, test in enumerate(result.test_results, 1):
        print(f"\nQuery {i}: {goldens[i - 1]['query']}")

        for metric in test.metrics_data:
            print(f"{metric.name}: {metric.score}")
            print(f"Reason: {metric.reason}")
            print(f"Passed: {metric.success}")

            if metric.name in scores and metric.score is not None:
                scores[metric.name].append(metric.score)

    print("\n--- Overall Results ---")

    for name, values in scores.items():
        print(f"{name}: {mean(values):.4f}" if values else f"{name}: No scores")

    return result


def run_local():
    return run(build_retriever())


if __name__ == "__main__":
    run_local()
