import click

from stix2graph.cli.graph import graph_group
from stix2graph.cli.stix import stix_group


@click.group()
def main_group():
    pass


main_group.add_command(stix_group)
main_group.add_command(graph_group)


if __name__ == "__main__":
    main_group()
