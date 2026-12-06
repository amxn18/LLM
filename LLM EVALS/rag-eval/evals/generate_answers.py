
import json
import time
from pathlib import Path

from src.generator import generate
from evals.harness import load_goldens

BASE_DIR = Path(__file__).resolve().parents[1]
GOLDEN_PATH = BASE_DIR / "goldens" / "faithfulness_dataset.json"
OUTPUT_PATH = BASE_DIR / "results" / "generated_answers.json"

def run():
    goldens = load_goldens(GOLDEN_PATH)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    results = json.loads(OUTPUT_PATH.read_text(encoding="utf-8")) if OUTPUT_PATH.exists() else []
    completed = {item["id"] for item in results}

    for g in goldens:
        if g["id"] in completed:
            continue

        answer = generate(g["query"], g["ideal_context"])

        results.append({
            "id": g["id"],
            "query": g["query"],
            "ideal_context": g["ideal_context"],
            "actual_output": answer,
        })

        OUTPUT_PATH.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Generated {g['id']} ({len(results)}/{len(goldens)})")
        time.sleep(2)

    print(f"\nSaved {len(results)} generated answers to {OUTPUT_PATH}")

if __name__ == "__main__":
    run()
