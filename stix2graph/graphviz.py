from typing import Optional
from dataclasses import dataclass
from networkx import MultiDiGraph

import subprocess
import tempfile
import os

from stix2graph.constants import DEFAULT_DOT_INDENT

DEFAULT_DPI = 300
DEFAULT_IMAGE_FORMAT = 'png'

DEFAULT_NODE_SHAPE = 'box'
DEFAULT_EDGE_COLOR = 'blue'

EDGE_STYLES = ['solid', 'dashed', 'dotted']
DEFAULT_EDGE_STYLE = 'solid'

# Direction to draw edges in (e.g. `TB` for top to bottom, `LR` for left to right)
DEFAULT_RANKDIR = 'TB'


@dataclass()
class DotConfig:
    indent: int = DEFAULT_DOT_INDENT
    node_shape: str = DEFAULT_NODE_SHAPE
    edge_color: str = DEFAULT_EDGE_COLOR
    generated_edge_color: Optional[str] = None  # Same as `edge_color` by default
    generated_edge_style: str = DEFAULT_EDGE_STYLE
    identity_edge_color: Optional[str] = None  # Same as `edge_color` by default
    identity_edge_style: str = DEFAULT_EDGE_STYLE
    rankdir: str = DEFAULT_RANKDIR


def draw_graph(g: MultiDiGraph, image_file_path: Optional[str] = None, dot_file_path: Optional[str] = None, config: Optional[DotConfig] = None, image_format: Optional[str] = None):
    if not (image_file_path or dot_file_path):
        raise ValueError("cannot draw graph without an output path - image_file_path or dot_file_path must be provided")

    with tempfile.TemporaryDirectory() as tmp_dir:
        dot_file_path = dot_file_path or os.path.join(tmp_dir, "graph.dot")
        export_graph_to_dot_file(g, dot_file_path, config=config)

        if image_file_path:
            render_dot_file(dot_file_path, image_file_path, image_format=image_format)


def export_graph_to_dot_file(g: MultiDiGraph, path: str, config: Optional[DotConfig] = None):
    dot = convert_graph_to_dot(g, config=config)
    with open(path, "w", encoding="utf-8") as f:
        f.write(dot)


def convert_graph_to_dot(
        g: MultiDiGraph,
        config: Optional[DotConfig] = None) -> str:

    config = config or DotConfig()

    indent = config.indent * " "
    node_shape = _get_graphviz_safe_str(config.node_shape)
    edge_color = _get_graphviz_safe_str(config.edge_color)
    generated_edge_color = _get_graphviz_safe_str(config.generated_edge_color or config.edge_color)
    generated_edge_style = _get_graphviz_safe_str(config.generated_edge_style)
    identity_edge_color = _get_graphviz_safe_str(config.identity_edge_color or config.edge_color)
    identity_edge_style = _get_graphviz_safe_str(config.identity_edge_style)
    rankdir = _get_graphviz_safe_str(config.rankdir)

    lines = [
        'digraph G {',
        f'{indent}rankdir={rankdir};',
        f'{indent}node [shape={node_shape}];',
        '',
    ]

    # Add nodes (labelled by ID, unless they have a `label` attribute)
    for k, data in g.nodes(data=True):
        line = f"{indent}{_get_graphviz_safe_str(k)} [label={_get_graphviz_safe_str(data.get('label', k))}];"
        lines.append(line)

    # Add edges (generated edges, and edges to identities, can have a different color and style)
    lines.append('')
    for u, v, data in g.edges(data=True):
        relationship_type = _get_graphviz_safe_str(data.get('relationship_type', ''))

        if data.get('evidence_refs'):
            color, style = generated_edge_color, f', style={generated_edge_style}'
        elif g.nodes[v].get('type') == 'identity':
            color, style = identity_edge_color, f', style={identity_edge_style}'
        else:
            color, style = edge_color, ''

        line = f'{indent}{_get_graphviz_safe_str(u)} -> {_get_graphviz_safe_str(v)} [label={relationship_type}, color={color}{style}];'
        lines.append(line)
    lines.append('')

    lines.append('}')

    return "\n".join(lines)


def _get_graphviz_safe_str(s: str) -> str:
    """
    Convert `s` to a quoted DOT string, which is safe to use as a node ID or attribute value.
    """
    s = str(s).replace('\\', '\\\\').replace('"', '\\"')
    return f'"{s}"'


def render_dot_file(input_path: str, output_path: str, dpi: int = DEFAULT_DPI, image_format: Optional[str] = None):
    # Infer the image format from the file extension by default (e.g. `.svg` -> `svg`)
    image_format = image_format or os.path.splitext(output_path)[1].lstrip('.').lower() or DEFAULT_IMAGE_FORMAT

    subprocess.run([
        "dot",
        f"-T{image_format}",
        f"-Gdpi={dpi}",
        input_path,
        "-o",
        output_path
    ], check=True)
