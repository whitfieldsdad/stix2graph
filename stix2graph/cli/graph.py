from typing import Optional

from networkx import MultiDiGraph
from stix2graph import graph_converter, graph_operations, graphviz, stix
from stix2graph.cli.search import filter_options, generate_relationships_option, input_options, search
from stix2graph.constants import DEFAULT_INCLUDE_IDENTITIES
from stix2graph.files import get_real_path
from stix2graph.graph_config import GraphConfig
from stix2graph.graphviz import DEFAULT_EDGE_COLOR, DEFAULT_EDGE_STYLE, EDGE_STYLES, DotConfig

import os
import subprocess

import click

DOT = 'dot'
IMAGE_FORMATS = ['png', 'svg', 'pdf']


@click.group(name='graph')
def graph_group():
    """
    Directed graphs
    """


@graph_group.command(name='draw')
@input_options
@click.option('-o', '--output-file', help='(image or DOT file; prints DOT if not provided)')
@click.option('--output-format', type=click.Choice([DOT, *IMAGE_FORMATS]), help='(default: based on the extension of the output file)')
@click.option('--edge-color', default=DEFAULT_EDGE_COLOR, show_default=True, help='(Graphviz color name or hex code, e.g. "#555555")')
@click.option('--generated-edge-color', help='(color of generated relationships; default: same as --edge-color)')
@click.option('--generated-edge-style', type=click.Choice(EDGE_STYLES), default=DEFAULT_EDGE_STYLE, show_default=True, help='(line style of generated relationships)')
@click.option('--identity-edge-color', help='(color of relationships to identities; default: same as --edge-color)')
@click.option('--identity-edge-style', type=click.Choice(EDGE_STYLES), default=DEFAULT_EDGE_STYLE, show_default=True, help='(line style of relationships to identities)')
@click.option('--include-identities/--exclude-identities', default=DEFAULT_INCLUDE_IDENTITIES, show_default=True, help='(whether to draw the identities that created or modified the other objects)')
@generate_relationships_option
@filter_options
def draw_command(output_file: Optional[str], output_format: Optional[str], edge_color: str, generated_edge_color: Optional[str], generated_edge_style: str, identity_edge_color: Optional[str], identity_edge_style: str, include_identities: bool, **search_options):
    """
    Draw a STIX 2 bundle as a directed graph

    Draws the objects that match the filters, and everything directly connected to them. Without filters, the entire
    bundle is drawn, which can be very slow for large bundles.

    Drawing images requires Graphviz (https://graphviz.org).

    \b
      -o graph.svg --name ARTEX
      -o graph.svg --name ARTEX --generate-relationships-from-relationship-descriptions
      -o graph.svg --type relationship -f "description contains ARTEX"
    """
    if not output_file and output_format in IMAGE_FORMATS:
        raise click.UsageError(f'-o/--output-file is required to draw a graph as {output_format}')

    _, store, objects = search(**search_options)
    if not objects:
        raise click.ClickException('no matching objects to draw')

    full_graph = graph_converter.get_graph_from_data_source(store, graph_config=GraphConfig(
        drop_unresolved_references=True,
    ))
    g = graph_operations.get_neighbourhood(full_graph, [o['id'] for o in objects])
    if not g:
        raise click.ClickException('no matching objects to draw - the objects at the ends of the matching relationships are missing')
    if include_identities:
        graph_operations.add_identity_references(g, full_graph)
    _add_labels(g)

    # Most nodes have many neighbours, which is easier to read as a tall image than as a wide one
    config = DotConfig(
        rankdir='LR',
        edge_color=edge_color,
        generated_edge_color=generated_edge_color,
        generated_edge_style=generated_edge_style,
        identity_edge_color=identity_edge_color,
        identity_edge_style=identity_edge_style,
    )
    if not output_file:
        click.echo(graphviz.convert_graph_to_dot(g, config=config))
        return

    path = get_real_path(output_file)
    if output_format is None and os.path.splitext(path)[1].lower() in ('.dot', '.gv'):
        output_format = DOT

    try:
        if output_format == DOT:
            graphviz.draw_graph(g, dot_file_path=path, config=config)
        else:
            graphviz.draw_graph(g, image_file_path=path, image_format=output_format, config=config)
    except FileNotFoundError as e:
        if e.filename == 'dot':
            raise click.ClickException("cannot draw graph - Graphviz isn't installed (the 'dot' command wasn't found)")
        raise click.ClickException(str(e))
    except subprocess.CalledProcessError as e:
        raise click.ClickException(f'cannot draw graph - dot failed with exit code {e.returncode}')
    except OSError as e:
        raise click.ClickException(str(e))


def _add_labels(g: MultiDiGraph) -> None:
    """
    Label nodes with their names and external IDs (e.g. `ARTEX (S9069)`), since STIX IDs aren't readable.
    """
    for n, data in g.nodes(data=True):
        name, external_id = data.get('name'), stix.get_external_id(data)
        if name and external_id:
            data['label'] = f'{name} ({external_id})'
        else:
            data['label'] = name or external_id or n
