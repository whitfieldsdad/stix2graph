"""
Parse command line filters (e.g. `type = malware`) into `stix2` filters.
"""

from typing import Any
from datetime import datetime

from stix2 import Filter
from stix2graph.timestamps import to_utc_datetime

import click
import csv
import re

_STIX_FILTER_PATTERN = re.compile(
    r'^\s*(?P<property>[\w.-]+?)\s*(?P<op>!=|>=|<=|=|>|<|\s(?:in|contains)\s)\s*(?P<value>.+?)\s*$',
    re.IGNORECASE | re.DOTALL,
)

# Objects of types that `stix2` doesn't know about (e.g. `x-mitre-tactic`) aren't parsed, so their timestamps are strings
_TIMESTAMP_PROPERTIES = ('created', 'modified')


class StixFilter(Filter):
    """
    A `stix2.Filter` whose value is text, and is converted to the type of the property that it's compared to.

    The type can't be determined when parsing a filter: `confidence` is a number, but `x_mitre_version` is a string that
    looks like one. `stix2.Filter` only converts timestamps.
    """
    __slots__ = ()

    def _check_property(self, stix_obj_property: Any) -> bool:
        if self.op == 'contains':
            # Substring match (each item of a list is checked separately)
            return isinstance(stix_obj_property, str) and self.value in stix_obj_property

        if self.property in _TIMESTAMP_PROPERTIES and isinstance(stix_obj_property, str):
            stix_obj_property = to_utc_datetime(stix_obj_property)

        try:
            if isinstance(self.value, tuple):
                value = tuple(_convert(v, stix_obj_property) for v in self.value)
            else:
                value = _convert(self.value, stix_obj_property)
            return Filter(self.property, self.op, value)._check_property(stix_obj_property)
        except (TypeError, ValueError) as e:
            raise ValueError(f"cannot apply '{self.op}' to property '{self.property}' with value {self.value!r}: {e}") from e


def parse_stix_filter(text: str) -> StixFilter:
    """
    Parse a STIX filter in the form `<property> <operator> <value>`.

    - Operators: =, !=, >, <, >=, <=, in, contains
    - Nested properties are separated by dots (e.g. `external_references.external_id = T1003`)
    - `in` accepts a comma-separated list (e.g. `type in malware, tool`)
    - Values can be quoted

    Raises:
        ValueError: If the filter is invalid.
    """
    match = _STIX_FILTER_PATTERN.match(text)
    if not match:
        raise ValueError(f"invalid STIX filter: {text!r} (expected '<property> <operator> <value>', e.g. 'type = malware')")

    op = match['op'].strip().lower()
    value = match['value']
    if op == 'in':
        value = [_unquote(v.strip()) for v in next(csv.reader([value], skipinitialspace=True))]
    else:
        value = _unquote(value)
    return StixFilter(match['property'], op, value)


def parse_stix_filters(ctx: click.Context, param: click.Parameter, values: tuple[str, ...]) -> list[StixFilter]:
    """
    Parse the values of a repeatable command line option (for use as a `click` callback).
    """
    try:
        return [parse_stix_filter(v) for v in values]
    except ValueError as e:
        raise click.BadParameter(str(e), ctx=ctx, param=param)


def _unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in '"\'':
        return value[1:-1]
    return value


def _convert(value: str, target: Any) -> Any:
    """
    Convert text to the type of `target`.
    """
    if isinstance(target, bool):
        if value.lower() not in ('true', 'false'):
            raise ValueError('expected true or false')
        return value.lower() == 'true'
    if isinstance(target, (int, float)):
        return float(value)
    if isinstance(target, datetime):
        return to_utc_datetime(value)
    return value
