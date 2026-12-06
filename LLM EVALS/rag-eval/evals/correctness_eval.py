
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from deepeval import evaluate
from deepeval.metrics import GEval
from deepeval.models import LiteLLMModel
from deepeval.test_case import LLMTestCase, SingleTurnParams

from evals.harness import summarize_by_metric, print_summary

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[1]
DATASET_PATH = BASE_DIR / "goldens" / "correctness_dataset.json"

THRESHOLD = 0.7

judge = LiteLLMModel(
    model="gemini/gemini-flash-lite-latest",
    api_key=os.getenv("GEMINI_API_KEY"),
    temperature=0,
)


def run_evaluation():
    with open(DATASET_PATH, encoding="utf-8") as f:
        dataset = json.load(f)

    all_results = []

    for index, item in enumerate(dataset, start=1):
        test_case = LLMTestCase(
            input=item["query"],
            actual_output=item["actual_output"],
            expected_output=item["expected_output"],
        )

        metric = GEval(
            name="Answer Correctness",
            evaluation_steps=[
                "Compare the actual output with the expected output.",
                "Check whether the actual output contains the key facts and concepts present in the expected output.",
                "Penalize factual contradictions, incorrect details, and important omissions.",
                "Accept semantically equivalent explanations even when the wording differs.",
                "Do not reward additional claims that contradict the expected output.",
                "Focus on factual accuracy and completeness rather than exact wording.",
            ],
            evaluation_params=[
                SingleTurnParams.INPUT,
                SingleTurnParams.ACTUAL_OUTPUT,
                SingleTurnParams.EXPECTED_OUTPUT,
            ],
            threshold=THRESHOLD,
            model=judge,
        )

        result = evaluate(
            test_cases=[test_case],
            metrics=[metric],
        )

        all_results.extend(result.test_results)

        print(f"Completed {index}/{len(dataset)}: {item['id']}")

    return summarize_by_metric(all_results)


if __name__ == "__main__":
    summary = run_evaluation()
    print_summary("Generator Answer Correctness", summary)
