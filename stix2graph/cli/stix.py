from typing import Optional

from stix2graph import relationship_generator, stix
from stix2graph.cli.search import filter_options, generate_relationships_option, input_options, read_bundle, search
from stix2graph.constants import DEFAULT_JSON_INDENT
from stix2graph.files import get_real_path
from stix2graph.stix_formatter import JSON, OUTPUT_FORMATS, OUTPUT_TYPES, STIX2_BUNDLE, format_stix_output

import click


@click.group(name='stix')
def stix_group():
    """
    STIX 2
    """


@stix_group.command(name='list')
@input_options
@generate_relationships_option
@click.option('-o', '--output-file')
@click.option('--output-type', type=click.Choice(OUTPUT_TYPES), default=STIX2_BUNDLE, show_default=True)
@click.option('--output-format', type=click.Choice(OUTPUT_FORMATS), default=JSON, show_default=True)
@click.option('--json-indent', type=click.IntRange(min=0), default=DEFAULT_JSON_INDENT, show_default=True, help='(number of spaces to indent JSON by; 0 for compact, single-line JSON)')
@filter_options
@click.option('--recalculate-bundle-id', is_flag=True, help='(recalculate the bundle ID)')
def list_objects(
    output_file: Optional[str],
    output_type: str,
    output_format: str,
    json_indent: int,
    recalculate_bundle_id: bool,
    **search_options,
):
    """
    Search for STIX 2 objects

    STIX filters have the form "PROPERTY OPERATOR VALUE", where the operator is one of: =, !=, >, <, >=, <=, in, contains

    \b
      -f "type in malware, tool"
      -f "name contains Cobalt"
      -f "modified >= 2024-01-01"
      -f "external_references.external_id = T1003"
      --type relationship --generate-relationships-from-relationship-descriptions
    """
    bundle, _, objects = search(recalculate_bundle_id=recalculate_bundle_id, **search_options)

    try:
        text = format_stix_output({**bundle, 'objects': objects}, output_type, output_format, json_indent=json_indent)
    except ValueError as e:
        raise click.ClickException(str(e))

    _write_output(text, output_file)


@stix_group.command(name='generate-relationships')
@input_options
@click.option('-o', '--output-file')
@click.option('--output-type', type=click.Choice(OUTPUT_TYPES), default=STIX2_BUNDLE, show_default=True)
@click.option('--output-format', type=click.Choice(OUTPUT_FORMATS), default=JSON, show_default=True)
@click.option('--json-indent', type=click.IntRange(min=0), default=DEFAULT_JSON_INDENT, show_default=True, help='(number of spaces to indent JSON by; 0 for compact, single-line JSON)')
@click.option('--source-type', 'source_types', multiple=True, help='(only generate relationships from objects of this type; can be repeated)')
@click.option('--target-type', 'target_types', multiple=True, help='(only generate relationships to objects of this type; can be repeated)')
@click.option('--generated-objects-only', is_flag=True, help='(only output the generated relationships, and the identity and extension definition that they reference)')
@click.option('--include-identities/--exclude-identities', default=True, show_default=True, help='(whether to output the identities that created or modified the other objects)')
@click.option('--include-markings/--exclude-markings', default=True, show_default=True, help='(whether to output the marking definitions that apply to the other objects)')
@click.option('--include-revoked', is_flag=True, help='(include revoked objects)')
@click.option('--include-deprecated', is_flag=True, help='(include deprecated objects)')
def generate_relationships(
    input_file: str,
    dataset_index: Optional[str],
    output_file: Optional[str],
    output_type: str,
    output_format: str,
    json_indent: int,
    source_types: tuple[str, ...],
    target_types: tuple[str, ...],
    generated_objects_only: bool,
    include_identities: bool,
    include_markings: bool,
    include_revoked: bool,
    include_deprecated: bool,
):
    """
    Generate relationships from the descriptions of relationships

    If the description of a relationship mentions the external ID of another object (e.g. S9069), the source of the
    relationship is related to that object, unless there's already a relationship between them.

    Outputs the generated relationships, their source and target objects, the relationships that they're based on, and
    the extension definition, identities, and marking definitions that those objects reference.

    \b
      -i enterprise-attack.json -o generated-relationships.json
      -i enterprise-attack.json -o generated-relationships.json --generated-objects-only
      -i enterprise-attack.json --source-type intrusion-set --target-type malware --target-type tool
    """
    bundle = read_bundle(
        input_file,
        dataset_index,
        include_deprecated=include_deprecated,
        include_revoked=include_revoked,
    )
    relationships = list(relationship_generator.generate_relationships_from_relationship_descriptions(
        bundle['objects'],
        source_types=source_types or None,
        target_types=target_types or None,
    ))
    generated = relationship_generator.add_supporting_objects(relationships, include_identities=include_identities)

    if not generated_objects_only:
        # The input can already contain the supporting objects, if relationships were previously added to it
        generated_ids = {o['id'] for o in generated}
        related = relationship_generator.get_related_objects(
            relationships,
            bundle['objects'],
            include_identities=include_identities,
            include_markings=include_markings,
        )
        generated.extend(o for o in related if o['id'] not in generated_ids)

    generated = stix.new_bundle(generated)

    try:
        text = format_stix_output(generated, output_type, output_format, json_indent=json_indent)
    except ValueError as e:
        raise click.ClickException(str(e))

    _write_output(text, output_file)


def _write_output(text: str, output_file: Optional[str]) -> None:
    if not output_file:
        click.echo(text, nl=bool(text))
        return

    try:
        with open(get_real_path(output_file), 'w', encoding='utf-8') as f:
            f.write(text + '\n' if text else '')
    except OSError as e:
        raise click.ClickException(str(e))
