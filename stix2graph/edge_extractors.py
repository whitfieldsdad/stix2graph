import dataclasses
from dataclasses import dataclass
from typing import Iterable, Iterator, List, Optional, Tuple
from stix2graph import relationship_generator, uniqueness
from stix2graph.edge_extractor_config import EdgeExtractorConfig

from stix2graph.constants import (
    DEFAULT_EXTRACT_GENERIC,
    DEFAULT_EXTRACT_MITRE_ATTACK,
    DEFAULT_EXTRACT_MITRE_MBC,
    DEFAULT_EXTRACT_MITRE_CAPEC,
)

STIX_ID = 'id'
EXTERNAL_ID = 'external_id'

# MITRE ATT&CK kill chain names and the domains they belong to
_MITRE_ATTACK_KILL_CHAINS = {
    'mitre-attack': 'enterprise-attack',
    'mitre-mobile-attack': 'mobile-attack',
    'mitre-ics-attack': 'ics-attack',
}

@dataclass()
class Edge:
    """
    Represents an edge between two STIX objects.
    """
    source_ref: str
    relationship_type: str
    target_ref: str
    relationship_id: Optional[str] = None
    source_ref_type: str = STIX_ID
    target_ref_type: str = STIX_ID
    description: Optional[str] = None

    # IDs of the `relationship` objects that a generated edge is based on (None if the edge wasn't generated)
    evidence_refs: Optional[List[str]] = None

    def get_uuid(self, include_description: bool = False) -> str:
        factors = {
            'source_ref': self.source_ref,
            'relationship_type': self.relationship_type,
            'target_ref': self.target_ref
        }
        if include_description and self.description is not None:
            factors['description'] = self.description
        return uniqueness.get_deterministic_uuid_from_json_like_data(factors)

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)


@dataclass()
class EdgeExtractor:
    config: EdgeExtractorConfig = dataclasses.field(default_factory=EdgeExtractorConfig)

    def iter_edges(self, objects: Iterable[dict]) -> Iterator[Edge]:
        raise NotImplementedError()


@dataclass()
class CompositeEdgeExtractor(EdgeExtractor):
    extractors: List[EdgeExtractor] = dataclasses.field(default_factory=list)

    # TODO: add data quality tests
    def iter_edges(self, objects: Iterable[dict]) -> Iterator[Edge]:
        objects = list(objects)
        seen = set()
        if self.extractors:
            for extractor in self.extractors:
                for edge in extractor.iter_edges(objects):
                    uuid = edge.get_uuid()
                    if uuid not in seen:
                        seen.add(uuid)
                        yield edge


def iter_identity_edges(o: dict) -> Iterator[Edge]:
    """
    Get edges from an object to the identities that created and last modified it.
    """
    for k, relationship_type in [
        ('created_by_ref', 'created-by'),
        ('x_mitre_modified_by_ref', 'modified-by')
    ]:
        if k in o:
            yield Edge(
                source_ref=o['id'],
                relationship_type=relationship_type,
                target_ref=o[k],
                description=o.get('description')
            )


@dataclass()
class GenericEdgeExtractor(EdgeExtractor):
    def iter_edges(self, objects: Iterable[dict]) -> Iterator[Edge]:
        for o in objects:
            t = o['type']

            # `relationship` objects
            if t == "relationship":
                yield Edge(
                    relationship_id=o['id'],
                    source_ref=o['source_ref'],
                    relationship_type=o['relationship_type'],
                    target_ref=o['target_ref'],
                    description=o.get('description'),
                    evidence_refs=relationship_generator.get_evidence_refs(o) or None
                )

            # Identity references (e.g. `created_by_ref`, `x_mitre_modified_by_ref`)
            if self.config.include_identities:
                yield from iter_identity_edges(o)

            # Marking references (e.g. `object_marking_refs`)
            if self.config.include_markings:
                for k, relationship_type in [
                    ('object_marking_refs', self.config.default_relationship_type),
                ]:
                    if k in o:
                        for ref in o[k]:
                            yield Edge(
                                source_ref=o['id'],
                                relationship_type=relationship_type,
                                target_ref=ref,
                                description=o.get('description')
                            )


@dataclass()
class MitreAttackEdgeExtractor(EdgeExtractor):
    def iter_edges(self, objects: Iterable[dict]) -> Iterator[Tuple[str, str, str]]:
        objects = list(objects)

        # Tactics in different domains can share a shortname (e.g. `execution`)
        tactic_ids = {}
        for o in objects:
            if o['type'] == 'x-mitre-tactic':
                for domain in o.get('x_mitre_domains') or _MITRE_ATTACK_KILL_CHAINS.values():
                    tactic_ids[(domain, o['x_mitre_shortname'])] = o['id']

        for o in objects:
            if o['type'] == 'attack-pattern':
                for phase in o.get('kill_chain_phases', []):
                    domain = _MITRE_ATTACK_KILL_CHAINS.get(phase['kill_chain_name'])
                    tactic_id = tactic_ids.get((domain, phase['phase_name']))
                    if tactic_id:
                        yield Edge(
                            source_ref=o['id'],
                            relationship_type=self.config.default_relationship_type,
                            target_ref=tactic_id,
                            description=o.get('description')
                        )

        for o in objects:
            t = o['type']

            # `x-mitre-matrix` objects
            if t == 'x-mitre-matrix':
                for tactic_ref in o.get('tactic_refs', []):
                    #yield o['id'], self.config.default_relationship_type, tactic_ref
                    yield Edge(
                        source_ref=o['id'],
                        relationship_type=self.config.default_relationship_type,
                        target_ref=tactic_ref,
                        description=o.get('description')
                    )

            # `x-mitre-detection-strategy` objects
            elif t == 'x-mitre-detection-strategy':
                for analytic_ref in o.get('x_mitre_analytic_refs', []):
                    yield Edge(
                        source_ref=analytic_ref,
                        relationship_type=self.config.default_relationship_type,
                        target_ref=o['id'],
                        description=o.get('description')
                    )

            # `x-mitre-analytic` objects
            elif t == 'x-mitre-analytic':
                for log_source in o.get('x_mitre_log_source_references', []):
                    data_component_ref = log_source.get('x_mitre_data_component_ref')
                    if data_component_ref:
                        yield Edge(
                            source_ref=o['id'],
                            relationship_type=self.config.default_relationship_type,
                            target_ref=data_component_ref,
                            description=o.get('description')
                        )


@dataclass()
class MitreMbcEdgeExtractor(EdgeExtractor):
    def iter_edges(self, objects: Iterable[dict]) -> Iterator[Tuple[str, str, str]]:
        objects = list(objects)

        for o in objects:
            t = o['type']

            # `malware-behavior` objects
            if t == 'malware-behavior':
                for objective_ref in o.get('objective_refs', []):
                    yield Edge(
                        source_ref=o['id'],
                        relationship_type=self.config.default_relationship_type,
                        target_ref=objective_ref,
                        description=o.get('description')
                    )

                for related_object_ref in o.get('related_object_refs', []):
                    yield Edge(
                        source_ref=o['id'],
                        relationship_type=self.config.default_relationship_type,
                        target_ref=related_object_ref,
                        description=o.get('description')
                    )

            # `malware-method` objects
            elif t == 'malware-method':
                behavior_ref = o.get('behavior_ref')
                if behavior_ref:
                    yield Edge(
                        source_ref=o['id'],
                        relationship_type=self.config.default_relationship_type,
                        target_ref=behavior_ref,
                        description=o.get('description')
                    )


@dataclass()
class MitreCapecEdgeExtractor(EdgeExtractor):
    def iter_edges(self, objects: Iterable[dict]) -> Iterator[Edge]:
        objects = list(objects)

        for o in objects:
            if o['type'] == 'attack-pattern':
                for k, relationship_type in [
                    ('x_capec_parent_of_refs', 'parent-of'),
                    ('x_capec_can_follow_refs', 'can-follow'),
                    ('x_capec_child_of_refs', 'child-of'),
                    ('x_capec_can_precede_refs', 'can-precede'),
                    ('x_capec_peer_of_refs', 'peer-of'),
                ]:
                    for ref in o.get(k, []):
                        yield Edge(
                            source_ref=o['id'],
                            relationship_type=relationship_type,
                            target_ref=ref,
                            description=o.get('description')
                        )

                for ref in o.get('external_references', []):
                    if ref.get('source_name') == 'ATTACK':
                        external_id = ref.get('external_id')
                        if external_id:
                            yield Edge(
                                source_ref=o['id'],
                                relationship_type=self.config.default_relationship_type,
                                target_ref=external_id,
                                target_ref_type=EXTERNAL_ID,
                                description=o.get('description')
                            )


@dataclass()
class RelationshipDescriptionEdgeExtractor(EdgeExtractor):
    """
    Generate edges from the external IDs mentioned in the descriptions of `relationship` objects.

    See `relationship_generator.generate_relationships_from_relationship_descriptions`.
    """
    def iter_edges(self, objects: Iterable[dict]) -> Iterator[Edge]:
        for r in relationship_generator.generate_relationships_from_relationship_descriptions(
            objects,
            source_types=self.config.generated_relationship_source_types,
            target_types=self.config.generated_relationship_target_types,
            relationship_type=self.config.generated_relationship_type,
        ):
            yield Edge(
                relationship_id=r['id'],
                source_ref=r['source_ref'],
                relationship_type=r['relationship_type'],
                target_ref=r['target_ref'],
                description=r['description'],
                evidence_refs=relationship_generator.get_evidence_refs(r),
            )


def get_edge_extractor(config: Optional[EdgeExtractorConfig] = None) -> CompositeEdgeExtractor:
    config = config or EdgeExtractorConfig()

    selection = (
        (config.extract_generic, GenericEdgeExtractor),
        (config.extract_mitre_attack, MitreAttackEdgeExtractor),
        (config.extract_mitre_mbc, MitreMbcEdgeExtractor),
        (config.extract_mitre_capec, MitreCapecEdgeExtractor),
        (config.generate_relationships_from_relationship_descriptions, RelationshipDescriptionEdgeExtractor),
    )
    extractors = [cls(config=config) for flag, cls in selection if flag]
    if not extractors:
        raise ValueError("At least one edge extractor must be selected.")
    return CompositeEdgeExtractor(config=config, extractors=extractors)
