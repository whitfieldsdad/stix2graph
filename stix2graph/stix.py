from typing import Iterable, Optional
import uuid

from stix2 import MemoryStore
from stix2graph.constants import DEFAULT_INCLUDE_REVOKED, \
    DEFAULT_INCLUDE_DEPRECATED, DEFAULT_REVOCATION_KEYS, \
    DEFAULT_DEPRECATION_KEYS, DEFAULT_ALIAS_KEYS
from stix2graph.type_hints import TIMESTAMP

import stix2graph.files
import json
import requests

EXTERNAL_ID_SOURCE_NAMES = [
    'mitre-attack',
    'mitre-mobile-attack',
    'mitre-ics-attack',
    'mitre-mbc',
    'capec',
    'cve',
]


def get_datastore(
        path: str, 
        include_deprecated: bool = DEFAULT_INCLUDE_DEPRECATED, 
        include_revoked: bool = DEFAULT_INCLUDE_REVOKED,
        recalculate_bundle_id: bool = False) -> MemoryStore:
    """
    Read data from a local or remote file into memory.

    Args:
        path: Path to the local file or URL.
        include_deprecated: Whether to include deprecated objects.
        include_revoked: Whether to include revoked objects.
        recalculate_bundle_id: Whether to recalculate the bundle ID.

    Returns:
        MemoryStore: The `stix2.MemoryStore` containing the loaded objects.
    """
    return MemoryStore(read_bundle(
        path,
        include_deprecated=include_deprecated,
        include_revoked=include_revoked,
        recalculate_bundle_id=recalculate_bundle_id,
    ))


def read_bundle(
        path: str,
        include_deprecated: bool = DEFAULT_INCLUDE_DEPRECATED,
        include_revoked: bool = DEFAULT_INCLUDE_REVOKED,
        recalculate_bundle_id: bool = False) -> dict:
    """
    Read a STIX 2 bundle from a local or remote file.

    Accepts the same arguments as `get_datastore`.
    """
    if path.startswith(('http://', 'https://')):
        response = requests.get(path)
        response.raise_for_status()
        bundle = response.json()
    else:
        path = stix2graph.files.get_real_path(path)
        with open(path, encoding='utf-8') as f:
            bundle = json.load(f)

    # Optionally drop deprecated objects
    if include_deprecated is False:
        bundle['objects'] = [o for o in bundle['objects'] if not is_deprecated(o)]

    # Optionally drop revoked objects
    if include_revoked is False:
        bundle['objects'] = [o for o in bundle['objects'] if not is_revoked(o)]

    # Optionally recalculate the bundle ID
    if recalculate_bundle_id:
        bundle['id'] = f'bundle--{uuid.uuid4()}'

    return bundle


def new_bundle(objects: Iterable[dict]) -> dict:
    """
    Create a STIX 2 bundle.
    """
    return {
        'type': 'bundle',
        'id': f'bundle--{uuid.uuid4()}',
        'objects': list(objects),
    }


def is_deprecated(o: dict, deprecation_keys: Iterable[str] = DEFAULT_DEPRECATION_KEYS) -> bool:
    """
    Check if a STIX 2 object is deprecated.

    Args:
        o: STIX 2 object.
        deprecation_keys: Keys to check for deprecation status. Defaults to DEFAULT_DEPRECATION_KEYS.

    Returns:
        bool: True if the object is deprecated, False otherwise.
    """
    for key in deprecation_keys or DEFAULT_DEPRECATION_KEYS:
        if o.get(key):
            return True

    if 'x_capec_status' in o and o['x_capec_status'] == 'Deprecated':
        return True

    return False


def is_revoked(o: dict, revocation_keys: Iterable[str] = DEFAULT_REVOCATION_KEYS) -> bool:
    """
    Check if a STIX 2 object is revoked.

    Args:
        o: STIX 2 object.
        revocation_keys: Keys to check for revocation status. Defaults to DEFAULT_REVOCATION_KEYS.

    Returns:
        bool: True if the object is revoked, False otherwise.
    """
    for key in revocation_keys or DEFAULT_REVOCATION_KEYS:
        if o.get(key):
            return True
    return False


# TODO: add support for external IDs as names (e.g. T1003)
def get_names(o: dict, include_aliases: bool = True, include_external_id: bool = False) -> Iterable[str]:
    """
    Get the name of a STIX 2 object.

    Args:
        o: STIX 2 object.
        include_aliases: Whether to include aliases in the returned names.
        include_external_id: Whether to include external IDs in the returned names.

    Returns:
        Iterable[str]: Names of the object, including aliases and/or external IDs if specified. Returns an empty set if no names are found.
    """
    names = set()

    if 'name' in o:
        names.add(o['name'])

    if include_aliases:
        for alias_key in DEFAULT_ALIAS_KEYS:
            if alias_key in o:
                for alias in o[alias_key]:
                    names.add(alias)

    if include_external_id:
        external_id = get_external_id(o)
        if external_id:
            names.add(external_id)

    return names


def get_type(o: dict) -> str:
    return o['type']


def get_stix_id(o: dict) -> str:
    return o['id']


def get_basic_details(o: dict) -> dict:
    """
    Get the basic details of a STIX 2 object. Details that the object doesn't have are None.

    `aliases` includes the object's name, which is always listed first, and is empty if the object has no names.
    """
    name = o.get('name')
    return {
        'id': o['id'],
        'type': o['type'],
        'external_id': get_external_id(o),
        'name': name,
        'aliases': sorted(get_names(o, include_aliases=True), key=lambda n: (n != name, n)),
        'description': o.get('description'),
        'created': get_create_time(o),
        'modified': get_last_modified_time(o),
    }


def get_create_time(o: dict) -> Optional[TIMESTAMP]:
    return o.get('created')

def get_last_modified_time(o: dict) -> Optional[TIMESTAMP]:
    return o.get('modified')


# TODO: add data quality tests
def get_external_id(o: dict) -> Optional[str]:
    """
    Get the external ID that identifies a STIX 2 object (e.g. `T1010`, `CAPEC-85`, `C0007`, or `CVE-2021-44228`).

    Most objects store it in `external_references`, which can also contain the IDs of other things (e.g. CAPEC attack
    patterns reference CWEs and ATT&CK techniques), so only sources in `EXTERNAL_ID_SOURCE_NAMES` are used. MITRE MBC
    objects store it in `obj_defn`.

    Args:
        o: STIX 2 object.

    Returns:
        Optional[str]: External ID, or None if the object doesn't have one.
    """
    for ref in [o.get('obj_defn', {}), *o.get('external_references', [])]:
        if ref.get('source_name') in EXTERNAL_ID_SOURCE_NAMES and ref.get('external_id'):
            return ref['external_id']
    return None


def get_map_of_internal_ids_to_external_ids(objects: Iterable[dict]) -> dict:
    m = {}
    for o in objects:
        external_id = get_external_id(o)
        if external_id:
            m[o['id']] = external_id
    return m


def get_map_of_external_ids_to_internal_ids(objects: Iterable[dict]) -> dict:
    m = get_map_of_internal_ids_to_external_ids(objects)
    return {v: k for k, v in m.items()}
