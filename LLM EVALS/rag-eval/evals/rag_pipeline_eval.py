
import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from deepeval import evaluate
from deepeval.test_case import LLMTestCase
from deepeval.metrics import (
    ContextualRelevancyMetric,
    FaithfulnessMetric,
    AnswerRelevancyMetric,
)
from deepeval.models import LiteLLMModel

from src.rag_pipeline import RagPipeline
from evals.harness import load_goldens

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[1]

GOLDEN_PATH = BASE_DIR / "goldens" / "faithfulness_dataset.json"
OUTPUTS_PATH = BASE_DIR / "results" / "rag_pipeline_outputs.json"
CHECKPOINT_PATH = BASE_DIR / "results" / "rag_triad_results.json"

THRESHOLD = 0.7
CASE_DELAY = 15
MAX_RETRIES = 5
REGENERATE_OUTPUTS = False

judge = LiteLLMModel(
    model="gemini/gemini-flash-lite-latest",
    api_key=os.getenv("GEMINI_API_KEY"),
    temperature=0,
)


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_suffix(".tmp")
    temp_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    temp_path.replace(path)


def load_json(path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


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


def generate_pipeline_outputs():
    if OUTPUTS_PATH.exists() and not REGENERATE_OUTPUTS:
        print("Using previously saved pipeline outputs.")
        return load_json(OUTPUTS_PATH, [])

    goldens = load_goldens(GOLDEN_PATH)
    rag = RagPipeline(fetch_k=10, top_k=5)
    outputs = []

    for index, item in enumerate(goldens, start=1):
        print(f"\nGenerating {index}/{len(goldens)}: {item['id']}")

        result = rag.invoke(item["query"])

        outputs.append({
            "id": item["id"],
            "query": item["query"],
            "context": result["context"],
            "answer": result["answer"],
        })

        save_json(OUTPUTS_PATH, outputs)
        print("Saved pipeline output.")

    return outputs


def is_transient_error(error):
    message = str(error).lower()
    return any(code in message for code in [
        "503",
        "429",
        "serviceunavailable",
        "ratelimit",
        "resource_exhausted",
        "temporarily unavailable",
        "high demand",
    ])


def evaluate_with_retry(test_case, metric):
    for attempt in range(MAX_RETRIES):
        try:
            return evaluate(
                test_cases=[test_case],
                metrics=[metric],
            )
        except Exception as error:
            if not is_transient_error(error) or attempt == MAX_RETRIES - 1:
                raise

            wait_time = min(60 * (2 ** attempt), 300)
            print(
                f"Temporary judge error: {error}\n"
                f"Retrying in {wait_time} seconds "
                f"({attempt + 1}/{MAX_RETRIES})..."
            )
            time.sleep(wait_time)


def extract_metric_result(evaluation, item_id, metric_key):
    test_result = evaluation.test_results[0]
    metric_results = getattr(test_result, "metrics_data", None)

    if metric_results is None:
        metric_results = getattr(test_result, "metrics", [])

    for result in metric_results:
        name = getattr(result, "name", "")
        if metric_key.lower() in name.lower():
            return {
                "id": item_id,
                "metric": metric_key,
                "score": getattr(result, "score", None),
                "success": getattr(result, "success", None),
                "reason": getattr(result, "reason", None),
            }

    raise RuntimeError(
        f"Could not find {metric_key} result for {item_id}"
    )


def run_evaluation(outputs):
    metrics = build_metrics()
    checkpoint = load_json(CHECKPOINT_PATH, [])

    completed = {
        (row["id"], row["metric"])
        for row in checkpoint
    }

    total = len(outputs) * len(metrics)
    count = len(completed)

    for item in outputs:
        test_case = LLMTestCase(
            input=item["query"],
            actual_output=item["answer"],
            retrieval_context=item["context"],
        )

        for metric in metrics:
            metric_key = metric.__class__.__name__

            if (item["id"], metric_key) in completed:
                print(f"Skipping completed: {item['id']} - {metric_key}")
                continue

            print(f"\nEvaluating {count + 1}/{total}: {item['id']} - {metric_key}")

            evaluation = evaluate_with_retry(test_case, metric)
            row = extract_metric_result(evaluation, item["id"], metric_key)

            checkpoint.append(row)
            completed.add((item["id"], metric_key))
            save_json(CHECKPOINT_PATH, checkpoint)

            count += 1
            print(
                f"Score: {row['score']} | "
                f"Passed: {row['success']}"
            )
            print("Checkpoint saved.")

            if count < total:
                time.sleep(CASE_DELAY)

    return checkpoint


def print_summary(results):
    print("\n========== RAG TRIAD SUMMARY ==========")

    metric_names = [
        "ContextualRelevancyMetric",
        "FaithfulnessMetric",
        "AnswerRelevancyMetric",
    ]

    for metric_name in metric_names:
        rows = [
            row for row in results
            if row["metric"] == metric_name and row["score"] is not None
        ]

        if not rows:
            print(f"\n{metric_name}: No results")
            continue

        scores = [row["score"] for row in rows]
        passed = sum(row["success"] is True for row in rows)

        print(f"\n{metric_name}")
        print(f"Average Score: {sum(scores) / len(scores):.4f}")
        print(f"Pass Rate: {passed / len(rows) * 100:.2f}%")
        print(f"Evaluated: {len(rows)}")


def run():
    outputs = generate_pipeline_outputs()
    results = run_evaluation(outputs)
    print_summary(results)


if __name__ == "__main__":
    run()
