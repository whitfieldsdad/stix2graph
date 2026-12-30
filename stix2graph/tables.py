from datetime import datetime
from typing import Any, Iterable, Optional

from stix2.utils import format_datetime


def to_markdown_table(rows: Iterable[dict], columns: Optional[Iterable[str]] = None) -> str:
    """
    Format a list of dictionaries as a Markdown table.

    Args:
        rows: Dictionaries that map column names to values. Missing values and None are left blank.
        columns: Columns to include, in order. Defaults to every key, in the order that they're first seen.

    Returns:
        str: Markdown table, or an empty string if there are no columns.
    """
    rows = list(rows)
    columns = list(columns) if columns is not None else list(dict.fromkeys(k for row in rows for k in row))
    if not columns:
        return ''

    lines = [columns, ['---'] * len(columns), *([row.get(c) for c in columns] for row in rows)]
    return '\n'.join(f"| {' | '.join(map(_format_cell, line))} |" for line in lines)


def _format_cell(value: Any) -> str:
    if value is None:
        return ''
    if isinstance(value, datetime):
        return format_datetime(value)
    if isinstance(value, (list, tuple, set)):
        return ', '.join(map(_format_cell, value))

    # Pipes and line breaks would otherwise end the cell or row
    return '<br>'.join(str(value).replace('|', '\\|').splitlines())
