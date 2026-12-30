from typing import Any, Iterable

from stix2graph import bundle_summaries, stix, tables
from stix2graph.constants import DEFAULT_JSON_INDENT
from stix2graph.datasets import Dataset
from stix2graph.json_encoder import JSONEncoder

import dataclasses
import itertools
import json

import yaml

STIX2_BUNDLE = 'stix2-bundle'
STIX2_BUNDLE_SUMMARY = 'stix2-bundle-summary'
BASIC = 'basic'
STIX2_OBJECTS = 'stix2-objects'
OBJECT_STIX_IDS = 'object-stix-ids'
OBJECT_TYPES = 'object-types'
OBJECT_NAMES = 'object-names'
OBJECT_ALIASES = 'object-aliases'
OBJECT_EXTERNAL_IDS = 'object-external-ids'

OUTPUT_TYPES = [
    STIX2_BUNDLE,
    STIX2_BUNDLE_SUMMARY,
    STIX2_OBJECTS,
    OBJECT_STIX_IDS,
    OBJECT_TYPES,
    OBJECT_NAMES,
    OBJECT_ALIASES,
    OBJECT_EXTERNAL_IDS,
    BASIC,
]

JSON = 'json'
JSONL = 'jsonl'
MARKDOWN = 'markdown'
YAML = 'yaml'

OUTPUT_FORMATS = [
    JSON,
    JSONL,
    MARKDOWN,
    YAML,
]

# Column names to use when formatting lists of values as tables
COLUMN_NAMES = {
    OBJECT_STIX_IDS: 'id',
    OBJECT_TYPES: 'type',
    OBJECT_NAMES: 'name',
    OBJECT_ALIASES: 'alias',
    OBJECT_EXTERNAL_IDS: 'external_id',
}


def _get_stix_output(bundle: dict, output_type: str) -> Any:
    objects = bundle['objects']
    if output_type == STIX2_BUNDLE:
        data = bundle
    elif output_type == STIX2_OBJECTS:
        data = objects
    elif output_type == STIX2_BUNDLE_SUMMARY:
        data = bundle_summaries.summarize(bundle)
    elif output_type == OBJECT_STIX_IDS:
        data = sorted([o['id'] for o in objects if 'id' in o])
    elif output_type == OBJECT_TYPES:
        data = sorted(set(o['type'] for o in objects))
    elif output_type == OBJECT_NAMES:
        data = sorted({o['name'] for o in objects if o.get('name')})
    elif output_type == OBJECT_ALIASES:
        data = sorted(set(itertools.chain.from_iterable([stix.get_names(o, include_aliases=True) for o in objects])))
    elif output_type == OBJECT_EXTERNAL_IDS:
        data = sorted(set(filter(bool, map(stix.get_external_id, objects))))
    elif output_type == BASIC:
        data = [stix.get_basic_details(o) for o in objects]
    else:
        raise ValueError(f"Unsupported output type: {output_type}")
    return data


def format_stix_output(bundle: dict, output_type: str = STIX2_BUNDLE, output_format: str = JSON, json_indent: int = DEFAULT_JSON_INDENT) -> str:
    """
    Format a STIX 2 bundle.

    Args:
        bundle: STIX 2 bundle.
        output_type: What to output (one of `OUTPUT_TYPES`).
        output_format: How to format it (one of `OUTPUT_FORMATS`).
        json_indent: Number of spaces to indent JSON by (0 for compact, single-line JSON). Ignored for other formats.

    Raises:
        ValueError: If the output type or format is unsupported, or can't be used together.
    """
    if output_format == JSON:
        return format_stix_json_output(bundle, output_type, indent=json_indent)
    elif output_format == JSONL:
        return format_stix_jsonl_output(bundle, output_type)
    elif output_format == MARKDOWN:
        return format_stix_markdown_output(bundle, output_type)
    elif output_format == YAML:
        return format_stix_yaml_output(bundle, output_type)
    raise ValueError(f"Unsupported output format: {output_format}")


def format_stix_json_output(bundle: dict, output_type: str, indent: int = DEFAULT_JSON_INDENT) -> str:
    return _to_json(_get_stix_output(bundle, output_type), indent=indent)


def format_stix_jsonl_output(bundle: dict, output_type: str) -> str:
    """
    Format a STIX 2 bundle as JSON Lines (i.e. one line per item). Bundles aren't supported, since they're a single object.
    """
    if output_type == STIX2_BUNDLE:
        raise ValueError(f"cannot format {output_type} as JSON Lines (try --output-type {STIX2_OBJECTS})")

    data = _get_stix_output(bundle, output_type)
    return _to_jsonl(data if isinstance(data, list) else [data])


def format_stix_yaml_output(bundle: dict, output_type: str) -> str:
    return _to_yaml(_get_stix_output(bundle, output_type))


def format_stix_markdown_output(bundle: dict, output_type: str) -> str:
    """
    Format a STIX 2 bundle as a Markdown table. Bundles and lists of STIX 2 objects aren't supported, since they're nested.
    """
    if output_type in (STIX2_BUNDLE, STIX2_OBJECTS):
        raise ValueError(f"cannot format {output_type} as a table (try --output-type {BASIC})")

    data = _get_stix_output(bundle, output_type)
    if output_type == STIX2_BUNDLE_SUMMARY:
        rows = [{'type': t, 'total_objects': n} for t, n in data.total_objects_by_type.items()]
        rows.append({'type': 'total', 'total_objects': data.total_objects})
    elif output_type in COLUMN_NAMES:
        rows = [{COLUMN_NAMES[output_type]: v} for v in data]
    else:
        rows = data
    return tables.to_markdown_table(rows)


def format_datasets(datasets: Iterable[Dataset], output_format: str = JSON) -> str:
    """
    Format a list of datasets. Fields that aren't set are left out.

    Raises:
        ValueError: If the output format is unsupported.
    """
    rows = [{k: v for k, v in dataclasses.asdict(d).items() if v is not None} for d in datasets]
    if output_format == JSON:
        return _to_json(rows)
    elif output_format == JSONL:
        return _to_jsonl(rows)
    elif output_format == MARKDOWN:
        return tables.to_markdown_table(rows)
    elif output_format == YAML:
        return _to_yaml(rows)
    raise ValueError(f"Unsupported output format: {output_format}")


def _to_json(data: Any, indent: int = DEFAULT_JSON_INDENT) -> str:
    # `json.dumps` still adds newlines if the indent is 0, so use `None` to output a single line
    separators = None if indent else (',', ':')
    text = json.dumps(data, cls=JSONEncoder, indent=indent or None, separators=separators, ensure_ascii=False)

    # Some descriptions contain Unicode line and paragraph separators, which some editors and tools treat as newlines
    return text.replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')


def _to_jsonl(rows: Iterable[Any]) -> str:
    return '\n'.join(_to_json(row, indent=0) for row in rows)


def _to_yaml(data: Any) -> str:
    # Convert to JSON types first so that `stix2` objects and timestamps are represented the same way as in JSON
    data = json.loads(_to_json(data))

    # The C implementation is much faster, but isn't always available
    dumper = getattr(yaml, 'CSafeDumper', yaml.SafeDumper)
    return yaml.dump(data, Dumper=dumper, sort_keys=False, allow_unicode=True, width=2**31 - 1).rstrip('\n')
