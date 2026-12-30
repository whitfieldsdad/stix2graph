from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from stix2graph import stix
from stix2graph.timestamps import to_utc_datetime


@dataclass()
class BundleSummary:
    total_objects: int = 0
    total_objects_by_type: dict[str, int] = field(default_factory=dict)
    min_created: datetime | None = None
    max_created: datetime | None = None
    min_modified: datetime | None = None
    max_modified: datetime | None = None


def summarize(bundle: dict) -> BundleSummary:
    """
    Count the objects in a STIX 2 bundle, in total and by type (most common first), and get the range of times that they
    were created and modified.
    """
    objects = bundle.get('objects', [])

    created = [to_utc_datetime(t) for t in map(stix.get_create_time, objects) if t]
    min_created = min(created) if created else None
    max_created = max(created) if created else None

    modified = [to_utc_datetime(t) for t in map(stix.get_last_modified_time, objects) if t]
    min_modified = min(modified) if modified else None
    max_modified = max(modified) if modified else None

    return BundleSummary(
        total_objects=len(objects),
        total_objects_by_type=dict(Counter(o['type'] for o in objects).most_common()),
        min_created=min_created,
        max_created=max_created,
        min_modified=min_modified,
        max_modified=max_modified,
    )
