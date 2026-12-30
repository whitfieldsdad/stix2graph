from dataclasses import dataclass
from typing import Optional, Tuple
from stix2graph.constants import DEFAULT_INCLUDE_IDENTITIES, DEFAULT_INCLUDE_MARKINGS, DEFAULT_RELATIONSHIP_TYPE, \
    DEFAULT_EXTRACT_GENERIC, DEFAULT_EXTRACT_MITRE_ATTACK, DEFAULT_EXTRACT_MITRE_CAPEC, DEFAULT_EXTRACT_MITRE_MBC, \
    DEFAULT_GENERATE_RELATIONSHIPS_FROM_RELATIONSHIP_DESCRIPTIONS, DEFAULT_GENERATED_RELATIONSHIP_SOURCE_TYPES, \
    DEFAULT_GENERATED_RELATIONSHIP_TARGET_TYPES, DEFAULT_GENERATED_RELATIONSHIP_TYPE


@dataclass()
class EdgeExtractorConfig:
    """
    Configuration for extracting edges from STIX objects.

    Attributes:
        extract_generic: Whether to extract edges common to any STIX 2 bundle (e.g. `relationship` objects).
        extract_mitre_attack: Whether to extract MITRE ATT&CK specific edges.
        extract_mitre_capec: Whether to extract MITRE CAPEC specific edges.
        extract_mitre_mbc: Whether to extract MITRE MBC specific edges.
        generate_relationships_from_relationship_descriptions: Whether to generate relationships from the external IDs mentioned in the descriptions of `relationship` objects.
        generated_relationship_source_types: The types of objects that generated relationships can start from (None for any type).
        generated_relationship_target_types: The types of mentioned objects that generated relationships can point to (None for any type).
        generated_relationship_type: The type of the generated relationships.
        include_identities: Whether to include references to identity objects (e.g. via `created_by_ref` or `x_mitre_modified_by_ref`).
        include_markings: Whether to include references to marking objects (e.g. via `object_marking_refs`).
        default_relationship_type: The default relationship type to use for edges without an explicit relationship type.
    """
    extract_generic: bool = DEFAULT_EXTRACT_GENERIC
    extract_mitre_attack: bool = DEFAULT_EXTRACT_MITRE_ATTACK
    extract_mitre_capec: bool = DEFAULT_EXTRACT_MITRE_CAPEC
    extract_mitre_mbc: bool = DEFAULT_EXTRACT_MITRE_MBC
    generate_relationships_from_relationship_descriptions: bool = DEFAULT_GENERATE_RELATIONSHIPS_FROM_RELATIONSHIP_DESCRIPTIONS
    generated_relationship_source_types: Optional[Tuple[str, ...]] = DEFAULT_GENERATED_RELATIONSHIP_SOURCE_TYPES
    generated_relationship_target_types: Optional[Tuple[str, ...]] = DEFAULT_GENERATED_RELATIONSHIP_TARGET_TYPES
    generated_relationship_type: str = DEFAULT_GENERATED_RELATIONSHIP_TYPE
    include_identities: bool = DEFAULT_INCLUDE_IDENTITIES
    include_markings: bool = DEFAULT_INCLUDE_MARKINGS
    default_relationship_type: str = DEFAULT_RELATIONSHIP_TYPE
