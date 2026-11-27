
"""
evaluator.py

Evaluation logic, separate from orchestration (main.py).

EXECUTION ACCURACY:
- Compares result DATA, ignores column names.
- Supports flexible column count (one extra or one fewer).
- Numeric comparison: 24395 == 24395.0
- Float noise tolerated (4 decimal places).
- Row order ignored by default.
- Optional order-sensitive comparison.

Dependencies:
- Python standard library only.
- No pandas or numpy.
"""

import math
from collections import Counter
from decimal import Decimal, InvalidOperation


# ---------- 1. Normalize Result Data ----------

def _extract_rows(result):
    """
    Convert different result formats into a list of rows.

    Supports:
    - SQLite cursor
    - SQLite fetchall() output
    - List of tuples/lists
    - Pandas DataFrame (duck-typed, without importing pandas)
    """

    if result is None:
        return None

    # DataFrame-like object
    if hasattr(result, "itertuples"):
        return [
            tuple(row)
            for row in result.itertuples(index=False, name=None)
        ]

    # SQLite cursor
    if hasattr(result, "fetchall"):
        return [
            tuple(row)
            for row in result.fetchall()
        ]

    # List / tuple of rows
    return [
        tuple(row) if isinstance(row, (list, tuple)) else (row,)
        for row in result
    ]


# ---------- 2. Canonicalize Cell Values ----------

def _canon_cell(value):
    """Normalize values before comparison."""

    if value is None:
        return "null:"

    if isinstance(value, bool):
        return f"str:{value}"

    if isinstance(value, float) and math.isnan(value):
        return "null:"

    # Numeric values
    if isinstance(value, (int, float, Decimal)):
        try:
            number = Decimal(str(value))

            if not number.is_finite():
                return f"str:{value}"

            number = number.quantize(Decimal("0.0001"))

            if number == number.to_integral_value():
                return f"num:{int(number)}"

            return f"num:{number.normalize()}"

        except (InvalidOperation, ValueError):
            return f"str:{value}"

    # Numeric strings
    text = str(value).strip()

    try:
        number = Decimal(text)

        if not number.is_finite():
            return f"str:{text}"

        number = number.quantize(Decimal("0.0001"))

        if number == number.to_integral_value():
            return f"num:{int(number)}"

        return f"num:{number.normalize()}"

    except InvalidOperation:
        return f"str:{text}"


# ---------- 3. Convert Rows ----------

def _canonical_rows(rows):
    return [
        tuple(_canon_cell(value) for value in row)
        for row in rows
    ]


# ---------- 4. Flexible Column Comparison ----------

def _is_subset(small_row, large_row):
    """
    Check whether all values in small_row exist in large_row.

    Counter preserves duplicate values.
    """

    small = Counter(small_row)
    large = Counter(large_row)

    return all(
        count <= large[value]
        for value, count in small.items()
    )


def _flexible_match(small_rows, large_rows, order_sensitive):
    """
    Match rows while allowing one extra or missing column.

    Uses bipartite matching so duplicate rows and ambiguous
    subset matches are handled correctly.
    """

    if order_sensitive:

        return all(
            _is_subset(small, large)
            for small, large in zip(small_rows, large_rows)
        )

    # Find all possible row matches
    candidates = []

    for small in small_rows:

        possible = [
            index
            for index, large in enumerate(large_rows)
            if _is_subset(small, large)
        ]

        if not possible:
            return False

        candidates.append(possible)

    # Match the most constrained rows first
    order = sorted(
        range(len(candidates)),
        key=lambda index: len(candidates[index])
    )

    matched = [-1] * len(large_rows)

    def assign(row_index, visited):

        for large_index in candidates[row_index]:

            if large_index in visited:
                continue

            visited.add(large_index)

            if (
                matched[large_index] == -1
                or assign(matched[large_index], visited)
            ):

                matched[large_index] = row_index
                return True

        return False

    return all(
        assign(row_index, set())
        for row_index in order
    )


# ---------- 5. Compare Results ----------

def compare_dataframes(
    gold_df,
    generated_df,
    order_sensitive=False
):
    """
    Compare gold and generated SQL results.

    The function name is retained for compatibility
    with the existing orchestration code.

    Inputs can be SQLite cursors, fetched rows,
    lists of tuples, or DataFrame-like objects.
    """

    gold_rows = _extract_rows(gold_df)
    generated_rows = _extract_rows(generated_df)

    if gold_rows is None or generated_rows is None:
        return False

    # Row count must match
    if len(gold_rows) != len(generated_rows):
        return False

    gold_rows = _canonical_rows(gold_rows)
    generated_rows = _canonical_rows(generated_rows)

    if not gold_rows:
        return True

    gold_cols = len(gold_rows[0])
    generated_cols = len(generated_rows[0])

    # Validate consistent row widths
    if any(len(row) != gold_cols for row in gold_rows):
        return False

    if any(len(row) != generated_cols for row in generated_rows):
        return False

    # Same column count: strict value comparison
    if gold_cols == generated_cols:

        if order_sensitive:
            return gold_rows == generated_rows

        return Counter(gold_rows) == Counter(generated_rows)

    # Different column count: allow exactly one column difference
    if abs(gold_cols - generated_cols) != 1:
        return False

    # Identify smaller and larger result sets
    if gold_cols < generated_cols:
        small_rows = gold_rows
        large_rows = generated_rows
    else:
        small_rows = generated_rows
        large_rows = gold_rows

    return _flexible_match(
        small_rows,
        large_rows,
        order_sensitive
    )


# ---------- 6. Evaluate One Result ----------

def evaluate_one(
    gold_df,
    generated_df,
    order_sensitive=False
):

    if generated_df is None:

        return {
            "correct": False,
            "reason": "sql_error"
        }

    try:

        correct = compare_dataframes(
            gold_df,
            generated_df,
            order_sensitive
        )

        return {
            "correct": correct,
            "reason": "match" if correct else "mismatch"
        }

    except Exception as e:

        return {
            "correct": False,
            "reason": f"compare_error: {e}"
        }
