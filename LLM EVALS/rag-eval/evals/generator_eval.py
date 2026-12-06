
import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from deepeval import evaluate
from deepeval.test_case import LLMTestCase
from deepeval.metrics import (
    FaithfulnessMetric,
    AnswerRelevancyMetric,
)
from deepeval.models import LiteLLMModel
from litellm.exceptions import (
    ServiceUnavailableError,
    RateLimitError,
)

from evals.harness import summarize_by_metric, print_summary

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[1]

RESULT_PATH = BASE_DIR / "results" / "generated_answers.json"
EVAL_RESULT_PATH = BASE_DIR / "results" / "generator_eval_results.json"

THRESHOLD = 0.7
CASE_DELAY = 20
MAX_RETRIES = 5

judge = LiteLLMModel(
    model="gemini/gemini-flash-lite-latest",
    api_key=os.getenv("GEMINI_API_KEY"),
    temperature=0,
)


def save_results(results):
    EVAL_RESULT_PATH.parent.mkdir(parents=True, exist_ok=True)
    EVAL_RESULT_PATH.write_text(
        json.dumps(results, indent=4),
        encoding="utf-8",
    )


def run():
    test_data = json.loads(
        RESULT_PATH.read_text(encoding="utf-8")
    )

    completed_results = {}

    if EVAL_RESULT_PATH.exists():
        completed_results = {
            item["id"]: item
            for item in json.loads(
                EVAL_RESULT_PATH.read_text(encoding="utf-8")
            )
        }

    for index, item in enumerate(test_data, start=1):
        case_id = item["id"]

        if case_id in completed_results:
            print(
                f"Skipping {case_id} "
                f"({index}/{len(test_data)}) - already evaluated"
            )
            continue

        test_case = LLMTestCase(
            input=item["query"],
            actual_output=item["actual_output"],
            retrieval_context=item["ideal_context"],
        )

        metrics = [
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

        for attempt in range(MAX_RETRIES):
            try:
                result = evaluate(
                    test_cases=[test_case],
                    metrics=metrics,
                )

                test_result = result.test_results[0]

                metric_results = {}

                for metric in test_result.metrics_data:
                    metric_results[metric.name] = {
                        "score": metric.score,
                        "success": metric.success,
                        "reason": metric.reason,
                    }

                completed_results[case_id] = {
                    "id": case_id,
                    "query": item["query"],
                    "metrics": metric_results,
                }

                save_results(
                    list(completed_results.values())
                )

                print(
                    f"Completed {index}/{len(test_data)} "
                    f"({case_id})"
                )

                break

            except (ServiceUnavailableError, RateLimitError) as e:
                if attempt == MAX_RETRIES - 1:
                    print(
                        f"Failed {case_id} after "
                        f"{MAX_RETRIES} attempts: {e}"
                    )
                    raise

                wait_time = 60 * (attempt + 1)

                print(
                    f"Gemini temporarily unavailable or rate-limited. "
                    f"Retrying in {wait_time}s "
                    f"(attempt {attempt + 1}/{MAX_RETRIES})..."
                )

                time.sleep(wait_time)

        if index < len(test_data):
            time.sleep(CASE_DELAY)

    return completed_results


def build_summary(results):
    buckets = {}

    for item in results.values():
        for name, metric in item["metrics"].items():
            bucket = buckets.setdefault(
                name,
                {"scores": [], "passed": 0, "total": 0},
            )

            bucket["total"] += 1
            bucket["scores"].append(metric["score"])

            if metric["success"]:
                bucket["passed"] += 1

    summary = {}

    for name, bucket in buckets.items():
        scores = bucket["scores"]

        summary[name] = {
            "n": bucket["total"],
            "pass_rate": (
                100 * bucket["passed"] / bucket["total"]
            ),
            "avg_score": sum(scores) / len(scores),
            "min_score": min(scores),
            "max_score": max(scores),
        }

    return summary


if __name__ == "__main__":
    results = run()

    summary = build_summary(results)

    print_summary("Generator Evaluation", summary)
