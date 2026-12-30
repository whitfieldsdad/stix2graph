from typing import Optional
from dataclasses import dataclass

from networkx import MultiDiGraph
from stix2graph.graph_summary_config import GraphSummaryConfig


@dataclass
class GraphSummary:
    total_nodes: Optional[int] = None
    total_edges: Optional[int] = None


def summarize(g: MultiDiGraph, config: Optional[GraphSummaryConfig] = None) -> GraphSummary:
    config = config or GraphSummaryConfig()
    return GraphSummary(
        total_nodes=g.number_of_nodes() if config.include_total_nodes else None,
        total_edges=g.number_of_edges() if config.include_total_edges else None
    )
