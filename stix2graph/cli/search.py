"""
Options and logic shared by commands that search for STIX 2 objects.
"""

from typing import Callable, Optional

from stix2 import MemoryStore
from stix2graph import datasets, relationship_generator, stix, stix_filter, stix_object_filter
from stix2graph.stix_object_filter import ObjectFilter

import click

_INPUT_OPTIONS = [
    click.option('-i', '--input-file', required=True, help='(local file path, URL, or dataset name; dataset names require -d/--dataset-index)'),
    click.option('-d', '--dataset-index', help='(list of datasets that can be used as input files: local file path, or name of a bundled list)'),
]

_FILTER_OPTIONS = [
    click.option('-f', '--stix-filter', 'stix_filters', multiple=True, callback=stix_filter.parse_stix_filters, metavar='FILTER', help='(e.g. "type = malware"; can be repeated)'),
    click.option('--match-all/--match-any', 'match_all_stix_filters', default=True, show_default=True, help='(whether objects must match all STIX filters, or at least one)'),
    click.option('--type', 'object_types', multiple=True),
    click.option('--stix-id', 'stix_ids', multiple=True),
    click.option('--name', 'names', multiple=True, help='(matches names and/or aliases)'),
    click.option('--external-id', 'external_ids', multiple=True),
    click.option('--min-created', 'min_created', help='(ISO 8601 timestamp)'),
    click.option('--max-created', 'max_created', help='(ISO 8601 timestamp)'),
    click.option('--min-modified', 'min_modified', help='(ISO 8601 timestamp)'),
    click.option('--max-modified', 'max_modified', help='(ISO 8601 timestamp)'),
    click.option('--include-revoked', 'include_revoked', is_flag=True, help='(include revoked objects)'),
    click.option('--include-deprecated', 'include_deprecated', is_flag=True, help='(include deprecated objects)'),
    click.option('--case-sensitive', 'case_sensitive', is_flag=True, help='(enable case-sensitive matching)'),
]


generate_relationships_option = click.option(
    '--generate-relationships-from-relationship-descriptions',
    is_flag=True,
    help='(also generate relationships from objects to the other objects mentioned in the descriptions of their relationships)',
)


def input_options(f: Callable) -> Callable:
    """
    Add the options that select a STIX 2 bundle (see `search`).
    """
    return _add_options(f, _INPUT_OPTIONS)


def filter_options(f: Callable) -> Callable:
    """
    Add the options that filter STIX 2 objects (see `search`).
    """
    return _add_options(f, _FILTER_OPTIONS)


def _add_options(f: Callable, options: list[Callable]) -> Callable:
    # Decorators are applied from the bottom up
    for option in reversed(options):
        f = option(f)
    return f


def read_bundle(input_file: str, dataset_index: Optional[str], **options) -> dict:
    """
    Read a STIX 2 bundle, using the values of the input options (see `stix.read_bundle` for the other options).

    Raises:
        click.ClickException: If the bundle can't be read.
    """
    try:
        return stix.read_bundle(datasets.resolve_source(input_file, dataset_index), **options)
    except (OSError, ValueError) as e:
        raise click.ClickException(str(e))


def search(
    input_file: str,
    dataset_index: Optional[str],
    stix_filters: list[stix_filter.StixFilter],
    match_all_stix_filters: bool,
    object_types: list[str],
    stix_ids: list[str],
    names: list[str],
    external_ids: list[str],
    min_created: Optional[str],
    max_created: Optional[str],
    min_modified: Optional[str],
    max_modified: Optional[str],
    include_revoked: bool,
    include_deprecated: bool,
    case_sensitive: bool,
    recalculate_bundle_id: bool = False,
    generate_relationships_from_relationship_descriptions: bool = False,
) -> tuple[dict, MemoryStore, list[dict]]:
    """
    Read a STIX 2 bundle, and search for objects in it, using the values of the input and filter options.

    If `generate_relationships_from_relationship_descriptions` is set, the generated relationships, and
    the identity and extension definition that they reference, are added to the bundle before searching, so the filters
    apply to them too.

    Returns:
        The bundle, a datastore containing all of its objects, and the objects that match the filters.

    Raises:
        click.ClickException: If the bundle can't be read, or a filter is invalid.
    """
    bundle = read_bundle(
        input_file,
        dataset_index,
        include_deprecated=include_deprecated,
        include_revoked=include_revoked,
        recalculate_bundle_id=recalculate_bundle_id,
    )

    if generate_relationships_from_relationship_descriptions:
        generated = relationship_generator.generate_relationships_from_relationship_descriptions(bundle['objects'])
        bundle['objects'].extend(relationship_generator.add_supporting_objects(generated))

    object_filter = ObjectFilter(
        object_types=object_types or None,
        stix_ids=stix_ids or None,
        names=names or None,
        external_ids=external_ids or None,
        min_created=min_created,
        max_created=max_created,
        min_modified=min_modified,
        max_modified=max_modified,
        include_deprecated_objects=include_deprecated,
        include_revoked_objects=include_revoked,
        case_sensitive=case_sensitive,
        stix_filters=stix_filters,
        match_all_stix_filters=match_all_stix_filters,
    )
    try:
        store = MemoryStore(bundle)
        objects = list(stix_object_filter.filter_stix_objects(store.query(), object_filter))
    except ValueError as e:
        raise click.ClickException(str(e))
    return bundle, store, objects
