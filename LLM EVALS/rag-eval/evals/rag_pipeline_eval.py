
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from deepeval import evaluate
from deepeval.test_case import LLMTestCase
from deepeval.metrics import (
    FaithfulnessMetric,
    AnswerRelevancyMetric,
    ContextualRelevancyMetric,
)
from deepeval.models import LiteLLMModel

from src.rag_pipeline import RagPipeline
from evals.harness import load_goldens, summarize_by_metric, print_summary

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[1]
GOLDEN_PATH = BASE_DIR / "goldens" / "faithfulness_dataset.json"

THRESHOLD = 0.7
CASE_DELAY = 15

judge = LiteLLMModel(
    model="gemini/gemini-flash-lite-latest",
    api_key=os.getenv("GEMINI_API_KEY"),
    temperature=0,
)


def build_metrics():
    return [
        ContextualRelevancyMetric(
            threshold=THRESHOLD,
            model=judge,
            include_reason=True,
        ),
        FaithfulnessMetric(
            threshold=THRESHOLD,
            model=judge,
            include_reason=True,
        ),
        AnswerRelevancyMetric(
            threshold=THRESHOLD,
            model=judge,
            include_reason=True,
        ),
    ]


def run(rag):
    goldens = load_goldens(GOLDEN_PATH)
    all_results = []

    metrics = build_metrics()
    total = len(goldens) * len(metrics)
    completed = 0

    for index, item in enumerate(goldens, start=1):
        print(f"\nPipeline: {index}/{len(goldens)} - {item['id']}")

        result = rag.invoke(item["query"])

        test_case = LLMTestCase(
            input=item["query"],
            actual_output=result["answer"],
            retrieval_context=result["context"],
        )

        for metric in metrics:
            completed += 1
            print(
                f"Evaluating {completed}/{total}: "
                f"{item['id']} - {metric.__class__.__name__}"
            )

            evaluation = evaluate(
                test_cases=[test_case],
                metrics=[metric],
            )

            all_results.extend(evaluation.test_results)

            print("Completed successfully")

            if completed < total:
                time.sleep(CASE_DELAY)

    return summarize_by_metric(all_results)


def run_local():
    rag = RagPipeline(fetch_k=10, top_k=5)
    return run(rag)


if __name__ == "__main__":
    summary = run_local()
    print_summary("Complete RAG Pipeline Evaluation", summary)
