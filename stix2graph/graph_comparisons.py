from networkx import MultiDiGraph
from stix2.utils import parse_into_datetime

from stix2graph.graph_converter import resolve_external_ids

LEFT_DIFF = "left-diff"
RIGHT_DIFF = "right-diff"
SYMMETRIC_DIFF = "symmetric-diff"
UNION = "union"
INTERSECTION = "intersection"
RELATED = "related"

COMPARISON_TYPES = [LEFT_DIFF, RIGHT_DIFF, SYMMETRIC_DIFF, UNION, INTERSECTION, RELATED]

LEFT = "left"
RIGHT = "right"
PRIORITY = "priority"
MIN_MODIFIED = "min_modified"
MAX_MODIFIED = "max_modified"

TIEBREAKERS = [LEFT, RIGHT, PRIORITY, MIN_MODIFIED, MAX_MODIFIED]


def compare(
        a: MultiDiGraph,
        b: MultiDiGraph,
        comparison_type: str,
        tiebreaker: str = LEFT) -> MultiDiGraph:
    """
    Compare two graphs, and return the result as a new graph.

    Nodes are matched by ID, and edges are matched by source, target, and key. External IDs (e.g. `T1574`) that are
    unresolved in one graph are matched to the objects in the other.

    Use `related` to get the edges that connect the two graphs (i.e. from an object that's only in one graph to an object
    that's only in the other), and `intersection` to get the nodes and edges that are in both.

    If a node or edge is in both graphs, the tiebreaker decides whose attributes to use:

    - `left`, `right`: use `a` or `b`
    - `priority`: use the graph with the highest `graph['priority']` (default: 0)
    - `min_modified`, `max_modified`: use the oldest or newest version of each node

    If only one of the graphs has attributes for a node (i.e. it's an unresolved reference in the other), they're always used.

    Ties are resolved in favour of `a`, and so are edges unless the tiebreaker is `right` or `priority`. The tiebreaker
    has no effect on left and right diffs, which always use the attributes from their own side.
    """
    if comparison_type not in COMPARISON_TYPES:
        raise ValueError(f'unknown comparison type: {comparison_type}')
    if tiebreaker not in TIEBREAKERS:
        raise ValueError(f'unknown tiebreaker: {tiebreaker}')

    a, b = resolve_external_ids(a, b), resolve_external_ids(b, a)

    if comparison_type == LEFT_DIFF:
        return _get_difference(a, b)
    elif comparison_type == RIGHT_DIFF:
        return _get_difference(b, a)
    elif comparison_type == SYMMETRIC_DIFF:
        result = _get_union(_get_difference(a, b), _get_difference(b, a))
    elif comparison_type == UNION:
        result = _get_union(a, b)
    elif comparison_type == RELATED:
        result = _get_related(a, b)
    else:
        result = _get_intersection(a, b)

    _break_ties(result, a, b, tiebreaker)
    return result


def _break_ties(g: MultiDiGraph, a: MultiDiGraph, b: MultiDiGraph, tiebreaker: str) -> None:
    """
    Set the attributes of the nodes and edges in `g` that are in both `a` and `b`.
    """
    if tiebreaker == PRIORITY:
        tiebreaker = RIGHT if b.graph.get('priority', 0) > a.graph.get('priority', 0) else LEFT

    for node, data in g.nodes(data=True):
        if node in a and node in b:
            chosen = _choose_node(node, a.nodes[node], b.nodes[node], tiebreaker)
            data.clear()
            data.update(chosen)

    edge_source = b if tiebreaker == RIGHT else a
    for u, v, key, data in g.edges(keys=True, data=True):
        if a.has_edge(u, v, key) and b.has_edge(u, v, key):
            data.clear()
            data.update(edge_source.edges[u, v, key])


def _choose_node(node: str, left: dict, right: dict, tiebreaker: str) -> dict:
    # Nodes without attributes are unresolved references to objects that weren't in the data source
    if not left or not right:
        return left or right
    elif tiebreaker == RIGHT:
        return right
    elif tiebreaker in (MIN_MODIFIED, MAX_MODIFIED):
        # Collapsed nodes are skipped because they have the attributes of an arbitrary object with the same label
        if all(data.get('id') == node and data.get('modified') for data in (left, right)):
            # Timestamps are strings if the object type isn't registered with the `stix2` library
            left_modified = parse_into_datetime(left['modified'])
            right_modified = parse_into_datetime(right['modified'])
            if tiebreaker == MIN_MODIFIED:
                return right if right_modified < left_modified else left
            return right if right_modified > left_modified else left
    return left


def _get_intersection(a: MultiDiGraph, b: MultiDiGraph) -> MultiDiGraph:
    intersection = MultiDiGraph()

    for node, data in a.nodes(data=True):
        if node in b:
            intersection.add_node(node, **data)

    for u, v, key, data in a.edges(keys=True, data=True):
        if b.has_edge(u, v, key):
            intersection.add_edge(u, v, key=key, **data)

    return intersection


def _get_difference(a: MultiDiGraph, b: MultiDiGraph) -> MultiDiGraph:
    """
    Get the nodes and edges that are in `a` but not in `b`.

    The endpoints of each edge are always included, even if they're also in `b`.
    """
    difference = MultiDiGraph()

    for node, data in a.nodes(data=True):
        if node not in b:
            difference.add_node(node, **data)

    for u, v, key, data in a.edges(keys=True, data=True):
        if not b.has_edge(u, v, key):
            for node in (u, v):
                difference.add_node(node, **a.nodes[node])
            difference.add_edge(u, v, key=key, **data)

    return difference


def _get_union(a: MultiDiGraph, b: MultiDiGraph) -> MultiDiGraph:
    """
    Get the nodes and edges that are in `a`, `b`, or both.

    `networkx.compose` isn't used because it merges the attributes of nodes and edges that are in both graphs.
    """
    union = MultiDiGraph()

    for g in (a, b):
        for node, data in g.nodes(data=True):
            if node not in union:
                union.add_node(node, **data)

        for u, v, key, data in g.edges(keys=True, data=True):
            if not union.has_edge(u, v, key):
                union.add_edge(u, v, key=key, **data)

    return union


def _get_related(a: MultiDiGraph, b: MultiDiGraph) -> MultiDiGraph:
    """
    Get the edges between objects that are only in `a` and objects that are only in `b`.
    """
    # Nodes without attributes don't count, since they're references to objects that weren't in the data source
    in_a = {node for node, data in a.nodes(data=True) if data}
    in_b = {node for node, data in b.nodes(data=True) if data}
    only_a, only_b = in_a - in_b, in_b - in_a

    union = _get_union(a, b)
    return union.edge_subgraph([
        (u, v, key) for u, v, key in union.edges(keys=True)
        if (u in only_a and v in only_b) or (u in only_b and v in only_a)
    ]).copy()
