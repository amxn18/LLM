
import time

from dotenv import load_dotenv
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_groq import ChatGroq

from response_utils import extract_text, clean_sql

load_dotenv()

# ---------- Candidate Models ----------

MODELS = [
    {
        "provider": "GROQ",
        "name": "GPT-OSS-20B",
        "model": "openai/gpt-oss-20b",
    },
    {
        "provider": "GROQ",
        "name": "GPT-OSS-120B",
        "model": "openai/gpt-oss-120b",
    },
    {
        "provider": "GROQ",
        "name": "Qwen-3.8-27B",
        "model": "qwen/qwen3.8-27b",
    },
    {
        "provider": "GROQ",
        "name": "Llama-3.3-70B",
        "model": "llama-3.3-70b-versatile",
    },
    {
        "provider": "GROQ",
        "name": "Llama-4-Scout-17B",
        "model": "meta-llama/llama-4-scout-17b-16e-instruct",
    },
]

# ---------- Model Factory ----------

def get_model(candidate):

    if candidate["provider"] == "GROQ":
        return ChatGroq(
            model=candidate["model"],
            temperature=0,
        )

    raise ValueError(f"Unknown provider: {candidate['provider']}")


# ---------- Standalone Model Testing ----------

def test_models():

    with open("schema.sql", encoding="utf-8") as f:
        schema = f.read().strip()

    question = "Who scored the most runs in 2024?"

    system_msg = (
        "You are a text-to-SQL generator. "
        "Given a database schema and a question, return "
        "a single SQL query that answers it. "
        "Use SQLite syntax. Return only the SQL query. "
        "Do not include Markdown code fences or explanations."
    )

    user_msg = (
        f"Schema:\n{schema}\n\n"
        f"Question: {question}\n\n"
        "SQL:"
    )

    messages = [
        SystemMessage(content=system_msg),
        HumanMessage(content=user_msg),
    ]

    for candidate in MODELS:

        print("\n" + "=" * 70)
        print(f"MODEL: {candidate['name']}")
        print(f"MODEL ID: {candidate['model']}")
        print("=" * 70)

        try:
            llm = get_model(candidate)

            start_time = time.perf_counter()
            response = llm.invoke(messages)
            latency = time.perf_counter() - start_time

            raw_output = extract_text(response)
            raw_sql = clean_sql(raw_output)

            print("\nRAW MODEL OUTPUT:")
            print(raw_output)

            print("\nCLEANED SQL:")
            print(raw_sql)

            print(f"\nLatency: {latency:.2f} seconds")

            usage = getattr(response, "usage_metadata", None)

            if usage:
                print("\nTOKEN USAGE:")
                print(f"Input tokens: {usage.get('input_tokens')}")
                print(f"Output tokens: {usage.get('output_tokens')}")
                print(f"Total tokens: {usage.get('total_tokens')}")

        except Exception as e:
            print("\nMODEL FAILED:")
            print(f"{type(e).__name__}: {e}")

        print("=" * 70)


if __name__ == "__main__":
    test_models()
