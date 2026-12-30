from typing import Iterable, Iterator, Optional
from dataclasses import dataclass

from stix2 import Filter
from stix2.datastore.filters import apply_common_filters
from stix2graph.timestamps import to_utc_datetime
from stix2graph.type_hints import TIMESTAMP
from stix2graph import stix, patterns


@dataclass()
class ObjectFilter:
    object_types: Optional[Iterable[str]] = None
    stix_ids: Optional[Iterable[str]] = None
    names: Optional[Iterable[str]] = None
    external_ids: Optional[Iterable[str]] = None
    min_created: Optional[TIMESTAMP] = None
    max_created: Optional[TIMESTAMP] = None
    min_modified: Optional[TIMESTAMP] = None
    max_modified: Optional[TIMESTAMP] = None
    include_deprecated_objects: bool = False
    include_revoked_objects: bool = False
    case_sensitive: bool = False

    # Arbitrary `stix2` filters (see `stix2graph.stix_filter` for parsing them from text)
    stix_filters: Optional[Iterable[Filter]] = None

    # Whether objects must match all of the STIX filters, or at least one of them
    match_all_stix_filters: bool = True


def filter_stix_objects(objects: Iterable[dict], f: ObjectFilter) -> Iterator[dict]:
    """
    Filter the provided STIX 2 objects.

    - By type
    - By STIX ID
    - By external ID
    - By name (including aliases)
    - By creation time
    - By modification time
    - By deprecated status
    - By revoked status
    - By `stix2` filters (matching all or any of them)

    Args:
        objects: An iterable of STIX 2 objects to filter.
        f: The object filter to apply.

    Yields:
        The filtered STIX 2 objects.
    """
    min_created, max_created, min_modified, max_modified = (
        None if t is None else to_utc_datetime(t)
        for t in (f.min_created, f.max_created, f.min_modified, f.max_modified)
    )

    stix_filters = list(f.stix_filters or [])

    for o in objects:

        # Filter objects by type (e.g. attack-pattern, malware)
        if f.object_types is not None and stix.get_type(o) not in f.object_types:
            continue

        # Filter deprecated objects
        if not f.include_deprecated_objects and stix.is_deprecated(o):
            continue

        # Filter revoked objects
        if not f.include_revoked_objects and stix.is_revoked(o):
            continue

        # Filter objects by external ID (e.g. T1003.003) (case insensitive)
        if f.external_ids is not None:
            external_id = stix.get_external_id(o)
            if external_id is None or external_id.lower() not in (i.lower() for i in f.external_ids):
                continue

        # Filter objects by STIX ID (e.g. attack-pattern--1234)
        if f.stix_ids is not None and stix.get_stix_id(o) not in f.stix_ids:
            continue

        # Filter objects by creation time
        if min_created is not None or max_created is not None:
            create_time = stix.get_create_time(o)
            if create_time is None:
                continue

            create_time = to_utc_datetime(create_time)
            if min_created is not None and create_time < min_created:
                continue

            if max_created is not None and create_time > max_created:
                continue

        # Filter objects by modification time
        if min_modified is not None or max_modified is not None:
            modified_time = stix.get_last_modified_time(o)
            if modified_time is None:
                continue

            modified_time = to_utc_datetime(modified_time)
            if min_modified is not None and modified_time < min_modified:
                continue

            if max_modified is not None and modified_time > max_modified:
                continue
        
        # Filter objects by name (including aliases)
        if f.names is not None:
            names = stix.get_names(o, include_aliases=True)
            if not patterns.any_matches_any(names, f.names, case_sensitive=f.case_sensitive):
                continue

        # Filter objects using STIX filters
        if stix_filters and not _matches_stix_filters(o, stix_filters, match_all=f.match_all_stix_filters):
            continue

        yield o


def _matches_stix_filters(o: dict, stix_filters: list[Filter], match_all: bool) -> bool:
    matches = (any(apply_common_filters([o], [stix_filter])) for stix_filter in stix_filters)
    return all(matches) if match_all else any(matches)
 