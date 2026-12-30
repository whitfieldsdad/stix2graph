from typing import Iterable, Iterator
from networkx import MultiDiGraph
from stix2graph import edge_extractors


def drop_nodes_by_type(g: MultiDiGraph, node_type: str) -> MultiDiGraph:
    nodes_to_remove = [n for n, d in g.nodes(data=True) if d.get('type') == node_type]
    g.remove_nodes_from(nodes_to_remove)
    return g


def get_neighbourhood(g: MultiDiGraph, ids: Iterable[str]) -> MultiDiGraph:
    """
    Get a copy of the part of a graph that contains the provided objects, and everything directly connected to them.

    Args:
        g: Graph.
        ids: STIX IDs. The ID of a `relationship` object selects its edge, any edges generated from it,
            and the nodes at both ends of them.
    """
    ids = set(ids)
    edges = [
        (u, v, key) for u, v, key, data in g.edges(keys=True, data=True)
        if u in ids or v in ids or data.get('relationship_id') in ids
        or not ids.isdisjoint(data.get('evidence_refs') or ())
    ]
    subgraph = MultiDiGraph()
    subgraph.add_nodes_from((n, data) for n, data in g.nodes(data=True) if n in ids)
    for u, v, key in edges:
        subgraph.add_node(u, **g.nodes[u])
        subgraph.add_node(v, **g.nodes[v])
        subgraph.add_edge(u, v, key=key, **g.edges[u, v, key])
    return subgraph


def add_identity_references(g: MultiDiGraph, other: MultiDiGraph) -> MultiDiGraph:
    """
    Add the identities that created or modified the objects in a graph, and edges to them.

    `relationship` objects are edges, so references from them to identities can't be added.

    Args:
        g: Graph to add identities to (e.g. from `get_neighbourhood`).
        other: Graph that contains the identities. Identities that aren't in it are skipped.
    """
    for n, data in list(g.nodes(data=True)):
        if 'id' not in data:
            continue
        for e in edge_extractors.iter_identity_edges(data):
            if e.target_ref in other:
                g.add_node(e.target_ref, **other.nodes[e.target_ref])
                g.add_edge(n, e.target_ref, key=e.relationship_type, **e.to_dict())
    return g
