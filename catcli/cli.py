import click
from catcli.core.repository import Repository
from catcli.utils.config import get_config

@click.group()
@click.option('--workdir', help='Working directory for catalogues')
@click.pass_context
def main(ctx, workdir):
    """Catalogue CLI - A data processing and cataloguing tool."""
    config = get_config(workdir)
    ctx.ensure_object(dict)
    ctx.obj['repo'] = Repository(config['workdir'])

@main.command()
@click.pass_context
def init(ctx):
    """Initialize the catalogue repository."""
    repo = ctx.obj['repo']
    repo.init()
    click.echo(f"Repository initialized at {repo.workdir}")

@main.command()
@click.argument('name')
@click.option('--format', type=click.Choice(['jsonl', 'csv', 'txt']), required=True)
@click.option('--input', 'input_path', required=True, help='Input file path')
@click.option('--new-version', is_flag=True, help='Create a new version of existing catalogue')
@click.pass_context
def add(ctx, name, format, input_path, new_version):
    """Add a new catalogue or create a new version of existing catalogue."""
    repo = ctx.obj['repo']
    if new_version:
        repo.create_new_version(name, format, input_path)
        click.echo(f"New version of catalogue '{name}' created successfully")
    else:
        repo.add_catalogue(name, format, input_path)
        click.echo(f"Catalogue '{name}' added successfully")

@main.command()
@click.pass_context
def list(ctx):
    """List all catalogues."""
    repo = ctx.obj['repo']
    catalogues = repo.list_catalogues()
    for catalogue in catalogues:
        click.echo(catalogue)

@main.command()
@click.argument('catalogue')
@click.argument('transform')
@click.option('--output-name', help='Name for the transformed catalogue')
@click.option('--params', help='Transform parameters as key=value pairs')
@click.pass_context
def transform(ctx, catalogue, transform, output_name, params):
    """Apply a transformation to a catalogue."""
    repo = ctx.obj['repo']
    
    # Parse parameters
    transform_params = {}
    if params:
        for param in params.split(','):
            if '=' in param:
                key, value = param.split('=', 1)
                # Try to convert to int or float if possible
                try:
                    value = int(value)
                except ValueError:
                    try:
                        value = float(value)
                    except ValueError:
                        pass  # Keep as string
                transform_params[key] = value
    
    repo.apply_transform(catalogue, transform, output_name, **transform_params)
    click.echo(f"Applied transform '{transform}' to catalogue '{catalogue}'")

@main.command()
@click.argument('catalogue')
@click.option('--format', type=click.Choice(['jsonl', 'csv', 'txt']), required=True)
@click.option('--output', 'output_path', required=True, help='Output file path')
@click.pass_context
def export(ctx, catalogue, format, output_path):
    """Export a catalogue in a specific format."""
    repo = ctx.obj['repo']
    repo.export_catalogue(catalogue, format, output_path)
    click.echo(f"Catalogue '{catalogue}' exported to {output_path}")

@main.command()
@click.argument('name')
@click.pass_context
def remove(ctx, name):
    """Remove a catalogue."""
    repo = ctx.obj['repo']
    if repo.remove_catalogue(name):
        click.echo(f"Catalogue '{name}' removed")
    else:
        click.echo(f"Catalogue '{name}' does not exist")

@main.command()
@click.argument('catalogue')
@click.argument('version')
@click.pass_context
def revert(ctx, catalogue, version):
    """Revert to a previous version."""
    repo = ctx.obj['repo']
    repo.revert_catalogue(catalogue, version)
    click.echo(f"Catalogue '{catalogue}' reverted to version {version}")

@main.command()
@click.argument('catalogue')
@click.pass_context
def versions(ctx, catalogue):
    """List all versions of a catalogue."""
    repo = ctx.obj['repo']
    versions = repo.list_versions(catalogue)
    if versions:
        click.echo(f"Versions for catalogue '{catalogue}':")
        for version in versions:
            click.echo(f"  {version}")
    else:
        click.echo(f"No versions found for catalogue '{catalogue}'")

@main.command()
@click.argument('catalogue')
@click.option('--output', 'output_path', required=True, help='Output archive path')
@click.pass_context
def compress(ctx, catalogue, output_path):
    """Compress a catalogue."""
    repo = ctx.obj['repo']
    repo.compress_catalogue(catalogue, output_path)
    click.echo(f"Catalogue '{catalogue}' compressed to {output_path}")

@main.command()
@click.argument('archive')
@click.option('--output', 'output_name', required=True, help='Output catalogue name')
@click.pass_context
def decompress(ctx, archive, output_name):
    """Decompress a catalogue archive."""
    repo = ctx.obj['repo']
    repo.decompress_catalogue(archive, output_name)
    click.echo(f"Archive '{archive}' decompressed as '{output_name}'")

if __name__ == '__main__':
    main()