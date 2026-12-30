from dataclasses import dataclass
from typing import Optional

from stix2graph.constants import DEFAULT_DROP_UNRESOLVED_REFERENCES, DEFAULT_INCLUDE_ORPHAN_NODES
from stix2graph.edge_extractors import EdgeExtractorConfig


@dataclass()
class GraphConfig:
    relabel_nodes_by: Optional[str] = None
    include_orphan_nodes: bool = DEFAULT_INCLUDE_ORPHAN_NODES
    drop_unresolved_references: bool = DEFAULT_DROP_UNRESOLVED_REFERENCES
    edge_extractor: Optional[EdgeExtractorConfig] = None
