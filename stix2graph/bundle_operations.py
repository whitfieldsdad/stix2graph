from stix2graph import stix_object_filter
from stix2graph.stix_object_filter import ObjectFilter

import uuid

RECALCULATE_BUNDLE_ID = True


def filter_bundle(
        bundle: dict, 
        f: ObjectFilter,
        recalculate_bundle_id: bool = RECALCULATE_BUNDLE_ID):
    """
    Filter a STIX 2 bundle.

    Args:
        bundle: The STIX 2 bundle to filter.
        f: The object filter to apply.
        recalculate_bundle_id: Whether to recalculate the bundle ID.

    Returns:
        The filtered STIX 2 bundle.
    """
    bundle_id = str(uuid.uuid4()) if recalculate_bundle_id else bundle['id']
    objects = list(stix_object_filter.filter_stix_objects(bundle['objects'], f))

    return {
        "type": "bundle",
        "id": bundle_id,
        "objects": objects,
    }

