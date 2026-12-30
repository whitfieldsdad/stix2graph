from dataclasses import dataclass, field
from typing import Any, Optional

from stix2graph import stix
from stix2graph.bundle_comparisons import get_objects_by_id


@dataclass()
class FieldChange:
    """
    A change to a top-level property of an object. `old` is None if the property was added, and `new` is None if it was removed.
    """
    key: str
    old: Any = None
    new: Any = None


@dataclass()
class ObjectChange:
    id: str
    type: str
    name: Optional[str] = None
    external_id: Optional[str] = None
    changes: list[FieldChange] = field(default_factory=list)


@dataclass()
class BundleChanges:
    """
    The changes between two bundles. Each object is only in one list.
    """
    added: list[dict] = field(default_factory=list)
    removed: list[dict] = field(default_factory=list)
    revoked: list[ObjectChange] = field(default_factory=list)
    deprecated: list[ObjectChange] = field(default_factory=list)
    modified: list[ObjectChange] = field(default_factory=list)


def get_bundle_changes(old_bundle: dict, new_bundle: dict) -> BundleChanges:
    """
    Get the changes between two versions of a STIX 2 bundle.

    Objects are matched by ID. If a bundle contains multiple versions of an object, only the newest is considered.

    Objects that are in both bundles are listed as `revoked` or `deprecated` if they became so in the new bundle (objects
    that became both are listed as `revoked`), or as `modified` if anything else about them changed. Objects that were
    already revoked or deprecated when they were added are listed as `added`.

    Args:
        old_bundle: The old STIX 2 bundle.
        new_bundle: The new STIX 2 bundle.

    Returns:
        The changes between the two bundles.
    """
    old_objects = get_objects_by_id(old_bundle.get('objects', []))
    new_objects = get_objects_by_id(new_bundle.get('objects', []))

    result = BundleChanges(
        added=[o for object_id, o in new_objects.items() if object_id not in old_objects],
        removed=[o for object_id, o in old_objects.items() if object_id not in new_objects],
    )
    for object_id, new in new_objects.items():
        old = old_objects.get(object_id)
        if old is None:
            continue

        changes = _get_field_changes(old, new)
        if not changes:
            continue

        change = ObjectChange(
            id=object_id,
            type=new['type'],
            name=new.get('name'),
            external_id=stix.get_external_id(new),
            changes=changes,
        )
        if stix.is_revoked(new) and not stix.is_revoked(old):
            result.revoked.append(change)
        elif stix.is_deprecated(new) and not stix.is_deprecated(old):
            result.deprecated.append(change)
        else:
            result.modified.append(change)

    return result


def _get_field_changes(old: dict, new: dict) -> list[FieldChange]:
    return [
        FieldChange(key=key, old=old.get(key), new=new.get(key))
        for key in sorted(old.keys() | new.keys())
        if old.get(key) != new.get(key)
    ]
