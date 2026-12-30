from collections import Counter
from typing import Optional, Union
from stix2graph.graph_config import GraphConfig
from stix2graph.edge_extractors import EXTERNAL_ID, STIX_ID, EdgeExtractor
from stix2 import MemoryStore
from networkx import MultiDiGraph
from stix2graph import edge_extractors, stix
import logging

logger = logging.getLogger(__name__)


# TODO: add priority
def get_graph_from_data_source(
        data_source: Union[str, MemoryStore], 
        edge_extractor: Optional[EdgeExtractor] = None, 
        graph_config: Optional[GraphConfig] = None,
        priority: int = 0):
    """
    Read objects from the provided STIX data sources into a directed graph.
    """
    if isinstance(data_source, str):
        data_source = stix.get_datastore(data_source)

    graph_config = graph_config or GraphConfig()
    
    g = MultiDiGraph()

    objects_by_id = {o['id']: o for o in data_source.query()}
    external_ids_to_internal_ids = stix.get_map_of_external_ids_to_internal_ids(objects_by_id.values())

    # Extract edges
    if edge_extractor is None:
        edge_extractor = edge_extractors.get_edge_extractor(graph_config.edge_extractor)

    edges = list(edge_extractor.iter_edges(objects_by_id.values()))

    # Add nodes
    for o in objects_by_id.values():
        t = o['type']
        if t != 'relationship':
            g.add_node(o['id'], **o)

    # Add edges
    external_ids = set()
    for e in edges:
        refs = []
        for ref, ref_type in ((e.source_ref, e.source_ref_type), (e.target_ref, e.target_ref_type)):
            if ref_type == EXTERNAL_ID:
                external_ids.add(ref)
                ref = external_ids_to_internal_ids.get(ref, ref)
            elif ref_type != STIX_ID:
                raise ValueError(f'unknown reference type: {ref_type}')
            refs.append(ref)

        if graph_config.drop_unresolved_references and any(ref not in objects_by_id for ref in refs):
            continue

        g.add_edge(*refs, key=e.relationship_type, **e.to_dict())

    if external_ids:
        resolved = external_ids & external_ids_to_internal_ids.keys()
        logger.info('Resolved %d/%d external IDs to internal IDs', len(resolved), len(external_ids))

    # Remove orphan nodes
    if not graph_config.include_orphan_nodes:
        orphan_nodes = [n for n in g.nodes if g.degree(n) == 0]
        g.remove_nodes_from(orphan_nodes)

    # Optionally reduce the graph by collapsing nodes with the same label
    if graph_config.relabel_nodes_by:
        g = _collapse_graph(g, graph_config.relabel_nodes_by)

    return g


def resolve_references(g: MultiDiGraph, follow_revoked: bool = False, drop_unresolved: bool = True) -> MultiDiGraph:
    """
    Get a copy of a graph with its unresolved references (i.e. nodes without attributes) resolved where possible.

    This is useful after combining graphs, since a reference that's unresolved in one graph can be resolved by another.

    Edges to and from external IDs (e.g. `T1574`) are moved to the objects with those IDs, if they're in the graph. The
    `source_ref` and `target_ref` of each edge still contain the original references.

    Args:
        g: Graph.
        follow_revoked: Whether to move edges to and from missing objects that were revoked to the objects that
            replaced them.
        drop_unresolved: Whether to drop references that couldn't be resolved, and their edges. Nodes that no longer
            have any edges are kept.
    """
    g = g.copy()
    unresolved = {n for n, data in g.nodes(data=True) if not data}

    replacements = _get_external_id_replacements(g, g)
    if follow_revoked:
        replacements.update((u, v) for u, v, key in g.edges(keys=True) if key == 'revoked-by' and u in unresolved)

    _replace_nodes(g, replacements)
    if drop_unresolved:
        g.remove_nodes_from(unresolved)
    return g


def resolve_external_ids(g: MultiDiGraph, other: MultiDiGraph) -> MultiDiGraph:
    """
    Get a copy of a graph where external IDs (e.g. `T1574`) are replaced with the IDs of the objects in another graph.

    Only the IDs are replaced, so the nodes still don't have any attributes.
    """
    g = g.copy()
    _replace_nodes(g, _get_external_id_replacements(g, other))
    return g


def _get_external_id_replacements(g: MultiDiGraph, other: MultiDiGraph) -> dict:
    """
    Map the unresolved external IDs in `g` to the IDs of the objects in `other`.
    """
    # Collapsed nodes are skipped because they have the attributes of an arbitrary object with the same label
    external_ids = {stix.get_external_id(data): n for n, data in other.nodes(data=True) if data.get('id') == n}
    return {n: external_ids[n] for n, data in g.nodes(data=True) if not data and n in external_ids}


def _replace_nodes(g: MultiDiGraph, replacements: dict) -> None:
    """
    Move edges to the nodes that replaced their endpoints, and remove the nodes that were replaced.
    """
    for u, v, key, data in list(g.edges(keys=True, data=True)):
        u, v = _get_replacement(u, replacements), _get_replacement(v, replacements)
        if u != v and not g.has_edge(u, v, key):
            g.add_edge(u, v, key=key, **data)

    g.remove_nodes_from([n for n in replacements if _get_replacement(n, replacements) != n])


def _get_replacement(node: str, replacements: dict) -> str:
    """
    Get the node that a reference should point to, by following a chain of replacements to the end.

    A chain can have more than one step. For example, if `A` was revoked by `B`, and `B` was revoked by `C`, then
    references to `A` should point to `C`:

        _get_replacement('A', {'A': 'B', 'B': 'C'})  # 'C'

    Nodes that haven't been replaced are returned as is, so this can be called on any node. If the replacements form a
    loop (e.g. `A` -> `B` -> `A`), this stops when it reaches a node that it's already seen, instead of running forever.

    Args:
        node: Node ID.
        replacements: Map of node IDs to the IDs of the nodes that replaced them.

    Returns:
        str: ID of the last node in the chain. It isn't guaranteed to be an object that's in the graph, since the last
            replacement can also be missing.
    """
    seen = set()
    while node in replacements and node not in seen:
        seen.add(node)
        node = replacements[node]
    return node


def _collapse_graph(g: MultiDiGraph, relabel_nodes_by: str) -> MultiDiGraph:
    """
    Merge nodes with the same label, and edges with the same source label, relationship type, and target label.

    Each merged edge has a `relationship_type`, and a `count` of the edges it replaced. Nodes without the
    `relabel_nodes_by` attribute keep their ID.

    `networkx.relabel_nodes` isn't used because it keeps every parallel edge, which is slow to relabel and to draw.
    """
    labels = {n: data.get(relabel_nodes_by, n) for n, data in g.nodes(data=True)}

    collapsed = MultiDiGraph()
    for n, data in g.nodes(data=True):
        collapsed.add_node(labels[n], **data)

    counts = Counter((labels[u], labels[v], data['relationship_type']) for u, v, data in g.edges(data=True))
    for (u, v, relationship_type), count in counts.items():
        collapsed.add_edge(u, v, key=relationship_type, relationship_type=relationship_type, count=count)
    return collapsed
