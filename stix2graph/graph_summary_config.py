from dataclasses import dataclass

DEFAULT_INCLUDE_TOTAL_NODES = True
DEFAULT_INCLUDE_TOTAL_EDGES = True


@dataclass
class GraphSummaryConfig:
    include_total_nodes: bool = DEFAULT_INCLUDE_TOTAL_NODES
    include_total_edges: bool = DEFAULT_INCLUDE_TOTAL_EDGES
