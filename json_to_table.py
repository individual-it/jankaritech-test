#!/usr/bin/env python3
"""Parse JSON data and convert it into a formatted ASCII table."""

import json
import sys
from typing import Any, Dict, List, Optional


def _stringify(value: Any) -> str:
    """Return a display string for a JSON value."""
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def parse_json_to_table(data: Any) -> str:
    """
    Convert JSON data into a formatted ASCII table.

    Supports a single object, a list of objects, or scalar values.
    """
    if isinstance(data, dict):
        rows = [data]
    elif isinstance(data, list):
        rows = data
    else:
        rows = [{"value": data}]

    if not rows:
        return "No data."

    normalized_rows: List[Dict[str, str]] = []
    for row in rows:
        if isinstance(row, dict):
            normalized_rows.append(
                {key: _stringify(value) for key, value in row.items()}
            )
        else:
            normalized_rows.append({"value": _stringify(row)})

    columns: List[str] = []
    seen = set()
    for row in normalized_rows:
        for key in row:
            if key not in seen:
                seen.add(key)
                columns.append(key)

    widths = {col: len(col) for col in columns}
    for row in normalized_rows:
        for col in columns:
            cell = row.get(col, "")
            widths[col] = max(widths[col], len(cell), len("*"))

    def dashed_separator() -> str:
        return "+" + "+".join("-" * (widths[col] + 2) for col in columns) + "+"

    def tilded_separator() -> str:
        return "+" + "+".join("~" * (widths[col] + 2) for col in columns) + "+"

    lines = [dashed_separator()]
    lines.append(
        "|" + "|".join(f" {col.ljust(widths[col])} " for col in columns) + "|"
    )
    lines.append(tilded_separator())

    for row in normalized_rows:
        lines.append(
            "|"
            + "|".join(
                f" {(row.get(col, '*')).ljust(widths[col])} " for col in columns
            )
            + "|"
        )

    lines.append(dashed_separator())
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    """Read JSON from stdin or a file and print a formatted table."""
    argv = argv if argv is not None else sys.argv[1:]
    if len(argv) > 1:
        print("Usage: json_to_table.py [FILE]", file=sys.stderr)
        return 1

    try:
        if argv:
            with open(argv[0], "r", encoding="utf-8") as file:
                raw = file.read()
        else:
            raw = sys.stdin.read()

        data = json.loads(raw)
    except OSError as exc:
        print(f"Error: cannot read file: {exc}", file=sys.stderr)
        return 1
    except json.JSONDecodeError as exc:
        print(f"Error: invalid JSON: {exc}", file=sys.stderr)
        return 1

    print(parse_json_to_table(data))
    return 0


if __name__ == "__main__":
    sys.exit(main())
