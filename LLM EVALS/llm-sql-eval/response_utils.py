
import re


def extract_text(response):
    """
    Extract textual content from LangChain model responses.
    Handles both string and list-based content.
    """

    content = response.content

    if isinstance(content, str):
        return content.strip()

    if isinstance(content, list):

        text_parts = []

        for block in content:

            if isinstance(block, str):
                text_parts.append(block)

            elif isinstance(block, dict):

                if block.get("type") == "text":
                    text_parts.append(block.get("text", ""))

        return "\n".join(text_parts).strip()

    return str(content)


def clean_sql(raw_output):
    """
    Remove Markdown SQL fences from model output.
    """

    sql = raw_output.strip()

    sql = re.sub(
        r"^```(?:sql)?\s*",
        "",
        sql,
        flags=re.IGNORECASE
    )

    sql = re.sub(r"\s*```$", "", sql)

    return sql.strip()
