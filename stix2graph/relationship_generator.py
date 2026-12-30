"""
Generate `relationship` objects from the descriptions of other `relationship` objects.
"""

import re
from collections import Counter
from typing import Iterable, Iterator, List, Optional

from stix2graph import stix, uniqueness
from stix2graph.constants import DEFAULT_GENERATED_RELATIONSHIP_SOURCE_TYPES, \
    DEFAULT_GENERATED_RELATIONSHIP_TARGET_TYPES, DEFAULT_GENERATED_RELATIONSHIP_TYPE, \
    GENERATED_RELATIONSHIP_LABELS, STIX2GRAPH_EVIDENCE_EXTENSION, STIX2GRAPH_IDENTITY

# Properties that contain the ID of an identity
_IDENTITY_REF_KEYS = ('created_by_ref', 'x_mitre_modified_by_ref')

# Citation keys can contain external IDs, but aren't part of the text
_CITATION_PATTERN = re.compile(r'\(Citation:[^)]*\)')

# Links to sub-techniques contain `T1003/001` instead of `T1003.001`
_SUBTECHNIQUE_PATH_PATTERN = re.compile(r'\b(T\d{4})/(\d{3})\b')


def generate_relationships_from_relationship_descriptions(
        objects: Iterable[dict],
        source_types: Optional[Iterable[str]] = DEFAULT_GENERATED_RELATIONSHIP_SOURCE_TYPES,
        target_types: Optional[Iterable[str]] = DEFAULT_GENERATED_RELATIONSHIP_TARGET_TYPES,
        relationship_type: str = DEFAULT_GENERATED_RELATIONSHIP_TYPE) -> Iterator[dict]:
    """
    Generate relationships from the external IDs mentioned in the descriptions of `relationship` objects.

    For example, `VAPOR PANDA (G1060) uses <technique>` relationships have descriptions that link to ARTEX (S9069), so
    `VAPOR PANDA related-to ARTEX` is generated, even though there's no `relationship` object between them.

    There's one relationship per pair of objects, and the `evidence_refs` of its `STIX2GRAPH_EVIDENCE_EXTENSION`
    extension lists the relationships that it's based on. Pairs that already have a `relationship` object between them (in either direction) are skipped.

    Args:
        objects: STIX 2 objects.
        source_types: The types of objects that generated relationships can start from (None for any type).
        target_types: The types of mentioned objects that generated relationships can point to (None for any type).
        relationship_type: The type of the generated relationships.
    """
    objects = list(objects)
    relationships = [o for o in objects if o['type'] == 'relationship']
    other_types = {o['type'] for o in objects} - {'relationship'}
    source_types = other_types if source_types is None else set(source_types)
    target_types = other_types if target_types is None else set(target_types)
    source_ids = {o['id'] for o in objects if o['type'] in source_types}

    # Different objects can have the same external ID
    targets = {}
    for o in objects:
        if o['type'] in target_types:
            external_id = stix.get_external_id(o)
            if external_id:
                targets.setdefault(external_id, []).append(o['id'])

    if not (source_ids and targets):
        return

    # Only match whole IDs (e.g. `T1003` isn't mentioned by `T1003.001`)
    pattern = re.compile(r'(?<![\w.])(?:' + '|'.join(map(re.escape, targets)) + r')(?!\w|\.\d)')

    related = {frozenset((r['source_ref'], r['target_ref'])) for r in relationships}
    evidence = {}
    for r in relationships:
        source_ref = r['source_ref']
        if source_ref not in source_ids or not r.get('description'):
            continue

        text = _CITATION_PATTERN.sub('', r['description'])
        text = _SUBTECHNIQUE_PATH_PATTERN.sub(r'\1.\2', text)
        for external_id in set(pattern.findall(text)):
            for target_ref in targets[external_id]:
                if source_ref != target_ref and frozenset((source_ref, target_ref)) not in related:
                    evidence.setdefault((source_ref, target_ref), []).append(r)

    for (source_ref, target_ref), evidence_relationships in sorted(evidence.items(), key=lambda item: item[0]):
        yield _new_relationship(source_ref, relationship_type, target_ref, evidence_relationships)


def _new_relationship(source_ref: str, relationship_type: str, target_ref: str, evidence: List[dict]) -> dict:
    """
    Create a relationship that combines the references and markings of the relationships it's based on.

    The ID only depends on the source, type, and target, so it's the same each time the relationship is generated.
    """
    evidence = sorted(evidence, key=lambda r: r['id'])
    uuid = uniqueness.get_deterministic_uuid_from_json_like_data({
        'source_ref': source_ref,
        'relationship_type': relationship_type,
        'target_ref': target_ref,
    })

    relationship = {
        'type': 'relationship',
        'spec_version': '2.1',  # Extensions require STIX 2.1, even if the evidence is STIX 2.0
        'id': f'relationship--{uuid}',
        'created_by_ref': STIX2GRAPH_IDENTITY['id'],
        'created': min(r['created'] for r in evidence),
        'modified': max(r['modified'] for r in evidence),
        'relationship_type': relationship_type,
        'description': _get_description(source_ref, target_ref, evidence),
        'source_ref': source_ref,
        'target_ref': target_ref,
        'labels': list(GENERATED_RELATIONSHIP_LABELS),
    }

    # Empty lists aren't allowed in STIX 2
    for key in ('external_references', 'object_marking_refs'):
        values = _get_unique(v for r in evidence for v in r.get(key, []))
        if values:
            relationship[key] = values

    relationship['extensions'] = {
        STIX2GRAPH_EVIDENCE_EXTENSION['id']: {
            'extension_type': 'property-extension',
            'evidence_refs': [r['id'] for r in evidence],
        }
    }
    return relationship


def add_supporting_objects(relationships: Iterable[dict], include_identities: bool = True) -> List[dict]:
    """
    Add the identity and extension definition that generated relationships reference (if there are any relationships).
    """
    relationships = list(relationships)
    if not relationships:
        return []
    identities = [STIX2GRAPH_IDENTITY] if include_identities else []
    return [*identities, STIX2GRAPH_EVIDENCE_EXTENSION, *relationships]


def get_related_objects(
        relationships: Iterable[dict],
        objects: Iterable[dict],
        include_identities: bool = True,
        include_markings: bool = True) -> List[dict]:
    """
    Get the sources and targets of generated relationships, and the relationships that they're based on.

    The objects at the other end of the relationships that they're based on (e.g. techniques) aren't included.

    Args:
        relationships: Generated relationships.
        objects: STIX 2 objects to search.
        include_identities: Whether to include the identities that created or modified any of the objects.
        include_markings: Whether to include the marking definitions that apply to any of the objects.
    """
    objects = list(objects)
    relationships = list(relationships)
    ids = {r[k] for r in relationships for k in ('source_ref', 'target_ref')}
    ids.update(ref for r in relationships for ref in get_evidence_refs(r))

    # Identities and markings can reference other identities and markings
    pending = [*relationships, *(o for o in objects if o['id'] in ids)]
    while pending:
        refs = set()
        for o in pending:
            if include_identities:
                refs.update(o[k] for k in _IDENTITY_REF_KEYS if k in o)
            if include_markings:
                refs.update(o.get('object_marking_refs', []))
                refs.update(m['marking_ref'] for m in o.get('granular_markings', []) if 'marking_ref' in m)
        refs -= ids
        ids |= refs
        pending = [o for o in objects if o['id'] in refs]
    return [o for o in objects if o['id'] in ids]


def get_evidence_refs(relationship: dict) -> List[str]:
    """
    Get the IDs of the relationships that a generated relationship is based on (empty if it wasn't generated).
    """
    extension = relationship.get('extensions', {}).get(STIX2GRAPH_EVIDENCE_EXTENSION['id'], {})
    return list(extension.get('evidence_refs', []))


def _get_description(source_ref: str, target_ref: str, evidence: List[dict]) -> str:
    """
    Describe what a relationship was generated from: the number of relationships, and the number of objects of each type
    that they connect or mention.

    For example, `Generated from 2 relationships between 1 intrusion-set object, 2 attack-pattern objects, and 1 tool object.`
    """
    refs = _get_unique([source_ref, *sorted(r['target_ref'] for r in evidence), target_ref])
    counts = Counter(ref.split('--')[0] for ref in refs)
    parts = [_pluralize(n, f'{t} object') for t, n in counts.items()]
    if len(parts) > 2:
        parts = [', '.join(parts[:-1]) + ',', parts[-1]]
    return f"Generated from {_pluralize(len(evidence), 'relationship')} between {' and '.join(parts)}."


def _pluralize(count: int, noun: str) -> str:
    return f'{count} {noun}' if count == 1 else f'{count} {noun}s'


def _get_unique(values: Iterable) -> list:
    # `external_references` aren't hashable
    unique = []
    for v in values:
        if v not in unique:
            unique.append(v)
    return unique
