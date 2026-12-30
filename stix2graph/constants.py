UUID_NAMESPACE = '8eba6e47-8446-447c-82a4-a3088e35e60d'

DEFAULT_JSON_INDENT = 4
DEFAULT_DOT_INDENT = 4

# Default filename to use when creating STIX 2 bundles
DEFAULT_STIX_BUNDLE_FILENAME = 'stix2-bundle.json'

# Whether or not to include revoked objects by default
DEFAULT_INCLUDE_REVOKED = False

# Whether or not to include deprecated objects by default
DEFAULT_INCLUDE_DEPRECATED = False

DEFAULT_REVOCATION_KEYS = ['revoked']
DEFAULT_DEPRECATION_KEYS = ['x_mitre_deprecated']
DEFAULT_ALIAS_KEYS = ['aliases', 'x_mitre_aliases', 'x_capec_alternate_terms']

# Which edge extractors to use by default
# - Edge extractors are used to extract relationships between STIX 2 objects and represent them as edges in a graph.
DEFAULT_EXTRACT_GENERIC = True       # Any STIX 2 bundle
DEFAULT_EXTRACT_MITRE_ATTACK = True  # MITRE ATT&CK
DEFAULT_EXTRACT_MITRE_MBC = True     # MITRE MBC
DEFAULT_EXTRACT_MITRE_CAPEC = True   # MITRE CAPEC

# Whether or not to generate relationships from the external IDs mentioned in the descriptions of `relationship` objects
DEFAULT_GENERATE_RELATIONSHIPS_FROM_RELATIONSHIP_DESCRIPTIONS = False

# Which types of objects generated relationships can start from (i.e. the source of the relationship), and point to (i.e. the mentioned object). None for any type
DEFAULT_GENERATED_RELATIONSHIP_SOURCE_TYPES = None
DEFAULT_GENERATED_RELATIONSHIP_TARGET_TYPES = None

# Type of the generated relationships
DEFAULT_GENERATED_RELATIONSHIP_TYPE = 'related-to'

# Labels to add to generated relationships
GENERATED_RELATIONSHIP_LABELS = ['generated']

# Identity that generated objects are attributed to (via `created_by_ref`)
STIX2GRAPH_IDENTITY = {
    'type': 'identity',
    'spec_version': '2.1',
    'id': 'identity--a7468140-938f-42a5-8bbe-4f467d99319c',
    'created': '2026-12-29T00:00:00.000Z',
    'modified': '2026-12-29T00:00:00.000Z',
    'name': 'stix2graph',
    'description': 'Open-source tool for converting STIX 2 bundles into directed graphs.',
    'identity_class': 'system',
}

# Extension that lists the objects that a generated object is based on
STIX2GRAPH_EVIDENCE_EXTENSION = {
    'type': 'extension-definition',
    'spec_version': '2.1',
    'id': 'extension-definition--6dd4b52f-2b61-4c3d-9c11-dcf62ac80f42',
    'created_by_ref': STIX2GRAPH_IDENTITY['id'],
    'created': '2026-12-29T00:00:00.000Z',
    'modified': '2026-12-29T00:00:00.000Z',
    'name': 'stix2graph evidence',
    'description': 'Links generated STIX 2 objects to the objects that they are based on.',
    'schema': 'Adds one required property: `evidence_refs` (list of type identifier), which contains the IDs of the STIX 2 objects that the generated object is based on.',
    'version': '1.0.0',
    'extension_types': ['property-extension'],
}

# Default relationship type
DEFAULT_RELATIONSHIP_TYPE = 'related-to'

DEFAULT_INCLUDE_ORPHAN_NODES = True

# Whether or not to drop edges that reference objects that aren't in the bundle (otherwise, missing objects are added as nodes without attributes)
DEFAULT_DROP_UNRESOLVED_REFERENCES = False

# Whether or not to include identities and identity references (i.e. `created_by_ref`, `x_mitre_modified_by_ref`, etc.)
DEFAULT_INCLUDE_IDENTITIES = False

# Whether or not to include markings definitions and marking references (e.g. copyright statements, TLP markings)
DEFAULT_INCLUDE_MARKINGS = False
