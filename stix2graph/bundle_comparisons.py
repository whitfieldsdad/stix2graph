from typing import Iterable
from uuid import UUID

from stix2.utils import parse_into_datetime

from stix2graph import stix
from stix2graph.uniqueness import get_deterministic_uuid_from_json_like_data


LEFT_DIFF = "left-diff"
RIGHT_DIFF = "right-diff"
SYMMETRIC_DIFF = "symmetric-diff"
UNION = "union"
INTERSECTION = "intersection"

COMPARISON_TYPES = [
    LEFT_DIFF, 
    RIGHT_DIFF, 
    SYMMETRIC_DIFF, 
    UNION, 
    INTERSECTION, 
]

LEFT = "left"
RIGHT = "right"
MIN_CREATED = "min_created"
MAX_CREATED = "max_created"
MIN_MODIFIED = "min_modified"
MAX_MODIFIED = "max_modified"

TIEBREAKERS = [
    LEFT, 
    RIGHT, 
    MIN_CREATED, 
    MAX_CREATED, 
    MIN_MODIFIED, 
    MAX_MODIFIED,
]


def compare(left_bundle: dict, right_bundle: dict, comparison_type: str, tiebreaker: str = MAX_MODIFIED) -> dict:
    """
    Compare two STIX 2 bundles, and return the result as a new bundle.

    Diffs compare whole objects, so an object that was changed in any way is in the left diff (old version), the right
    diff (new version), and the symmetric diff (both versions, with the same ID).

    Unions and intersections match objects by ID, and contain one version of each object. If an object is in both
    bundles, the tiebreaker decides which version to use:

    - `left`, `right`: use the version from the left or right bundle
    - `min_created`, `max_created`: use the version with the oldest or newest `created` timestamp
    - `min_modified`, `max_modified`: use the version with the oldest or newest `modified` timestamp (default: `max_modified`)

    The right version is used if the timestamps are equal, or if either is missing (e.g. marking definitions don't have
    a `modified` timestamp). If a bundle contains multiple versions of an object, only the newest is considered. The
    tiebreaker has no effect on diffs.

    Args:
        left_bundle: The left STIX 2 bundle.
        right_bundle: The right STIX 2 bundle.
        comparison_type: The type of comparison to perform (see `COMPARISON_TYPES`).
        tiebreaker: How to choose between versions of objects that are in both bundles (see `TIEBREAKERS`).

    Returns:
        A new STIX 2 bundle containing the matching objects.
    """
    if comparison_type not in COMPARISON_TYPES:
        raise ValueError(f'unknown comparison type: {comparison_type}')
    if tiebreaker not in TIEBREAKERS:
        raise ValueError(f'unknown tiebreaker: {tiebreaker}')

    left_objects = left_bundle.get('objects', [])
    right_objects = right_bundle.get('objects', [])

    if comparison_type in (LEFT_DIFF, RIGHT_DIFF, SYMMETRIC_DIFF):
        objects = _get_diff(left_objects, right_objects, comparison_type)
    else:
        objects = _get_union_or_intersection(left_objects, right_objects, comparison_type, tiebreaker)
    return stix.new_bundle(objects)


def _get_diff(left_objects: Iterable[dict], right_objects: Iterable[dict], comparison_type: str) -> list[dict]:
    left = _get_objects_by_content(left_objects)
    right = _get_objects_by_content(right_objects)

    objects = []
    if comparison_type in (LEFT_DIFF, SYMMETRIC_DIFF):
        objects.extend(o for k, o in left.items() if k not in right)
    if comparison_type in (RIGHT_DIFF, SYMMETRIC_DIFF):
        objects.extend(o for k, o in right.items() if k not in left)
    return objects


def _get_union_or_intersection(
        left_objects: Iterable[dict],
        right_objects: Iterable[dict],
        comparison_type: str,
        tiebreaker: str) -> list[dict]:
    left = get_objects_by_id(left_objects)
    right = get_objects_by_id(right_objects)

    objects = []
    for object_id, o in (left | right).items():
        if object_id in left and object_id in right:
            objects.append(_choose_object(left[object_id], right[object_id], tiebreaker))
        elif comparison_type == UNION:
            objects.append(o)
    return objects


def _get_objects_by_content(objects: Iterable[dict]) -> dict[UUID, dict]:
    """
    Index objects by a hash of their content (the order of keys doesn't matter, but the order of lists does).
    """
    return {get_deterministic_uuid_from_json_like_data(o): o for o in objects}


def get_objects_by_id(objects: Iterable[dict]) -> dict[str, dict]:
    """
    Index objects by ID, keeping the newest version of each object.
    """
    objects_by_id = {}
    for o in objects:
        object_id = o['id']
        if object_id in objects_by_id:
            o = _choose_object(objects_by_id[object_id], o, MAX_MODIFIED)
        objects_by_id[object_id] = o
    return objects_by_id


def _choose_object(left: dict, right: dict, tiebreaker: str) -> dict:
    if tiebreaker == LEFT:
        return left
    if tiebreaker == RIGHT:
        return right

    key = 'created' if tiebreaker in (MIN_CREATED, MAX_CREATED) else 'modified'
    if not left.get(key) or not right.get(key):
        return right

    # Parse timestamps, since they can have different levels of precision
    left_time, right_time = parse_into_datetime(left[key]), parse_into_datetime(right[key])
    if tiebreaker in (MIN_CREATED, MIN_MODIFIED):
        return left if left_time < right_time else right
    return left if left_time > right_time else right
