"""
main.py - Text-to-SQL Model Evaluation Orchestrator

Runs candidate models against golden_hard.csv and saves:
- eval_results.csv: structured per-question results
- eval_results.md: readable Markdown report, updated incrementally
"""

import csv
import json
import sqlite3
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import SystemMessage, HumanMessage

from test1 import MODELS, get_model
from response_utils import extract_text, clean_sql
from evaluator import evaluate_one


# ============================================================
# CONFIGURATION
# ============================================================

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

DB_PATH = BASE_DIR / "ipl_db.sqlite3"
SCHEMA_PATH = BASE_DIR / "schema.sql"
GOLDEN_PATH = BASE_DIR / "golden_hard.csv"
RESULTS_PATH = BASE_DIR / "eval_results.csv"
REPORT_PATH = BASE_DIR / "eval_results.md"

SYSTEM_PROMPT = (
    "You are an expert text-to-SQL generator. "
    "Given a database schema and a natural language question, "
    "generate exactly one SQL query that answers the question. "
    "Use SQLite syntax. "
    "Return only the SQL query without Markdown fences or explanations. "
    "Do not generate INSERT, UPDATE, DELETE, DROP, or other write operations."
)

RESULT_COLUMNS = [
    "model",
    "provider",
    "model_id",
    "id",
    "difficulty",
    "correct",
    "reason",
    "generation_latency",
    "execution_latency",
    "sql",
]


# ============================================================
# LOGGING: TERMINAL + MARKDOWN REPORT
# ============================================================

def log(message="", markdown=True):
    """Print to terminal and append the same content to the Markdown report."""
    print(message, flush=True)

    if markdown:
        with open(REPORT_PATH, "a", encoding="utf-8") as report:
            report.write(str(message) + "\n")


def initialize_report():
    """Start a fresh report for this evaluation run."""
    with open(REPORT_PATH, "w", encoding="utf-8") as report:
        report.write("# Text-to-SQL Evaluation Report\n\n")
        report.write(
            f"- **Started:** {datetime.now().astimezone().strftime('%Y-%m-%d %H:%M:%S %Z')}\n"
        )
        report.write(f"- **Database:** `{DB_PATH.name}`\n")
        report.write(f"- **Golden dataset:** `{GOLDEN_PATH.name}`\n")
        report.write(f"- **Candidate models:** {len(MODELS)}\n\n")
        report.write("---\n\n")


def save_results(all_rows):
    """Rewrite the CSV with all completed question results."""
    with open(
        RESULTS_PATH,
        mode="w",
        encoding="utf-8",
        newline="",
    ) as file:
        writer = csv.DictWriter(file, fieldnames=RESULT_COLUMNS)
        writer.writeheader()
        writer.writerows(all_rows)


def append_model_start(candidate):
    log("\n## Model: " + candidate["name"])
    log(f"- **Provider:** {candidate['provider']}")
    log(f"- **Model ID:** `{candidate['model']}`")
    log("\n| Question | Difficulty | Verdict | Generation | Execution |")
    log("|---:|---|---|---:|---:|")


def append_question_details(result_row):
    """Write full per-question details, including generated SQL, to Markdown."""
    qid = result_row["id"]
    difficulty = result_row["difficulty"]
    verdict = "PASS" if result_row["correct"] else "FAIL"

    gen_latency = result_row["generation_latency"]
    exec_latency = result_row["execution_latency"]

    gen_text = f"{gen_latency:.2f}s" if gen_latency is not None else "N/A"
    exec_text = f"{exec_latency:.4f}s" if exec_latency is not None else "N/A"

    # Table row is concise; detailed information follows below.
    log(
        f"| {qid} | {difficulty} | **{verdict}** | {gen_text} | {exec_text} |"
    )

    log(f"\n### Question {qid} — {difficulty}")
    log(f"- **Verdict:** {verdict}")
    log(f"- **Reason:** {result_row['reason']}")
    log(f"- **Generation latency:** {gen_text}")
    log(f"- **Execution latency:** {exec_text}")
    log("\n**Generated SQL:**")

    sql = result_row["sql"] or "-- No SQL generated"
    log("```sql")
    log(sql)
    log("```")
    log("\n---")


# ============================================================
# VALIDATION
# ============================================================

def validate_files():
    required_files = [DB_PATH, SCHEMA_PATH, GOLDEN_PATH]

    for file_path in required_files:
        if not file_path.exists():
            raise FileNotFoundError(
                f"Required file not found: {file_path}"
            )


# ============================================================
# LOAD SCHEMA AND GOLDEN DATASET
# ============================================================

def load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as file:
        return file.read().strip()


def load_golden():
    """Load golden dataset and normalize CSV headers/whitespace."""
    with open(
        GOLDEN_PATH,
        mode="r",
        encoding="utf-8-sig",
        newline="",
    ) as file:
        reader = csv.DictReader(file, skipinitialspace=True)

        if reader.fieldnames:
            reader.fieldnames = [
                name.strip() for name in reader.fieldnames
            ]

        rows = []
        for row in reader:
            cleaned_row = {
                key.strip(): value.strip() if isinstance(value, str) else value
                for key, value in row.items()
                if key is not None
            }
            rows.append(cleaned_row)

    if not rows:
        raise ValueError("Golden dataset is empty.")

    required_columns = {
        "id",
        "question",
        "difficulty",
        "order_sensitive",
        "gold_result_json",
        "gold_sql",
    }

    missing = required_columns - set(rows[0].keys())
    if missing:
        raise ValueError(
            f"Golden dataset is missing columns: {missing}"
        )

    return rows


# ============================================================
# PROMPT CONSTRUCTION AND SQL GENERATION
# ============================================================

def build_messages(question, schema):
    user_prompt = (
        f"Database Schema:\n{schema}\n\n"
        f"Question: {question}\n\n"
        "SQL:"
    )

    return [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_prompt),
    ]


def generate_sql(question, schema, llm):
    messages = build_messages(question, schema)

    start_time = time.perf_counter()
    response = llm.invoke(messages)
    latency = time.perf_counter() - start_time

    raw_output = extract_text(response)
    sql = clean_sql(raw_output)

    if not sql:
        raise ValueError("Model returned empty SQL.")

    return sql, latency


# ============================================================
# GOLD RESULT RECONSTRUCTION
# ============================================================

def gold_result_to_rows(gold_result_json):
    obj = json.loads(gold_result_json)

    if "rows" not in obj or "columns" not in obj:
        raise ValueError("Invalid gold_result_json format.")

    columns = obj["columns"]
    rows = obj["rows"]

    if not isinstance(columns, list) or not isinstance(rows, list):
        raise ValueError("Gold result columns/rows must be lists.")

    for row in rows:
        if len(row) != len(columns):
            raise ValueError(
                "Gold result row width does not match column count."
            )

    return [tuple(row) for row in rows]


# ============================================================
# SQL EXECUTION AND EVALUATION
# ============================================================

def run_sql(sql):
    """Execute generated SQL in SQLite read-only mode."""
    start_time = time.perf_counter()

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA query_only = ON")
        cursor = conn.execute(sql)
        rows = cursor.fetchall()

    latency = time.perf_counter() - start_time
    return rows, latency


def evaluate_query(gold_rows, generated_sql, order_sensitive):
    try:
        generated_rows, execution_latency = run_sql(generated_sql)
    except sqlite3.Error as error:
        return {
            "correct": False,
            "reason": f"sql_error: {error}",
        }, None
    except Exception as error:
        return {
            "correct": False,
            "reason": f"execution_error: {error}",
        }, None

    verdict = evaluate_one(
        gold_rows,
        generated_rows,
        order_sensitive,
    )

    return verdict, execution_latency


# ============================================================
# MAIN EVALUATION ORCHESTRATOR
# ============================================================

def run_eval():
    validate_files()

    schema = load_schema()
    golden = load_golden()
    total_questions = len(golden)

    all_rows = []
    scoreboard = {}

    initialize_report()

    log("# Evaluation Configuration")
    log(f"- **Database:** `{DB_PATH.name}`")
    log(f"- **Golden dataset:** `{GOLDEN_PATH.name}`")
    log(f"- **Golden questions:** {total_questions}")
    log(f"- **Candidate models:** {len(MODELS)}")
    log("\n---")

    log("\n# Model Evaluation")

    for candidate in MODELS:
        model_name = candidate["name"]
        provider = candidate["provider"]
        model_id = candidate["model"]

        log("\n" + "=" * 75)
        log(f"MODEL: {model_name}")
        log(f"PROVIDER: {provider}")
        log(f"MODEL ID: {model_id}")
        log("=" * 75)

        append_model_start(candidate)

        try:
            llm = get_model(candidate)
        except Exception as error:
            error_message = (
                f"Model initialization failed: "
                f"{type(error).__name__}: {error}"
            )
            log(f"\n**MODEL INITIALIZATION FAILED:** {error_message}")

            scoreboard[model_name] = {
                "correct": 0,
                "total": 0,
                "accuracy": 0.0,
                "failed": True,
                "error": error_message,
            }

            log("\n---")
            save_results(all_rows)
            continue

        correct = 0
        model_rows = []

        for g in golden:
            qid = g["id"]
            question = g["question"]
            difficulty = g["difficulty"]

            order_sensitive = (
                str(g["order_sensitive"]).strip().upper()
                in {"TRUE", "1", "YES"}
            )

            try:
                gold_rows = gold_result_to_rows(
                    g["gold_result_json"]
                )
            except Exception as error:
                raise ValueError(
                    f"Invalid gold result for question {qid}: {error}"
                ) from error

            generated_sql = ""
            generation_latency = None
            execution_latency = None

            try:
                generated_sql, generation_latency = generate_sql(
                    question,
                    schema,
                    llm,
                )
            except Exception as error:
                verdict = {
                    "correct": False,
                    "reason": f"gen_error: {type(error).__name__}: {error}",
                }
            else:
                verdict, execution_latency = evaluate_query(
                    gold_rows,
                    generated_sql,
                    order_sensitive,
                )

            is_correct = verdict["correct"]
            if is_correct:
                correct += 1

            gen_text = (
                f"{generation_latency:.2f}s"
                if generation_latency is not None
                else "N/A"
            )
            exec_text = (
                f"{execution_latency:.4f}s"
                if execution_latency is not None
                else "N/A"
            )
            mark = "OK" if is_correct else "XX"

            terminal_line = (
                f"#{qid} [{difficulty}] {mark} "
                f"| {verdict['reason']} "
                f"| Gen: {gen_text} "
                f"| Exec: {exec_text}"
            )
            log(terminal_line, markdown=False)
            # Store concise question result in the report's table/details.
            append_question_details({
                "id": qid,
                "difficulty": difficulty,
                "correct": is_correct,
                "reason": verdict["reason"],
                "generation_latency": generation_latency,
                "execution_latency": execution_latency,
                "sql": generated_sql,
            })

            result_row = {
                "model": model_name,
                "provider": provider,
                "model_id": model_id,
                "id": qid,
                "difficulty": difficulty,
                "correct": is_correct,
                "reason": verdict["reason"],
                "generation_latency": generation_latency,
                "execution_latency": execution_latency,
                "sql": generated_sql,
            }

            all_rows.append(result_row)
            model_rows.append(result_row)

            # Persist after every question so partial runs are retained.
            save_results(all_rows)

        attempted = len(model_rows)
        accuracy = (correct / attempted * 100) if attempted else 0.0

        scoreboard[model_name] = {
            "correct": correct,
            "total": attempted,
            "accuracy": accuracy,
            "failed": False,
        }

        log("\n### Model Summary")
        log(f"- **Correct:** {correct}/{attempted}")
        log(f"- **Execution accuracy:** {accuracy:.2f}%")
        log("\n---")

    # ========================================================
    # FINAL SCOREBOARD
    # ========================================================

    log("\n# Final Scoreboard")
    log("| Model | Correct | Total | Execution Accuracy | Status |")
    log("|---|---:|---:|---:|---|")

    for candidate in MODELS:
        name = candidate["name"]
        score = scoreboard[name]

        if score["failed"]:
            log(f"| {name} | 0 | 0 | N/A | Initialization failed |")
        else:
            log(
                f"| {name} | {score['correct']} | {score['total']} "
                f"| {score['accuracy']:.2f}% | Completed |"
            )

    log("\n# Output Files")
    log(f"- `{RESULTS_PATH.name}` — structured per-question results")
    log(f"- `{REPORT_PATH.name}` — complete Markdown evaluation report")
    log("\nEvaluation completed.")

    save_results(all_rows)

    print(f"\nCSV results saved -> {RESULTS_PATH}")
    print(f"Markdown report saved -> {REPORT_PATH}")


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    try:
        run_eval()
    except Exception as error:
        error_message = (
            f"EVALUATION ABORTED: {type(error).__name__}: {error}"
        )
        print(f"\n{error_message}")

        # Preserve fatal error in the report if report creation has begun.
        try:
            with open(REPORT_PATH, "a", encoding="utf-8") as report:
                report.write(f"\n## Evaluation Aborted\n\n{error_message}\n")
        except OSError:
            pass
