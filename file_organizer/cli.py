"""CLI entry point for file-organizer."""

import click
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn

from .organizer import FileOrganizer
from .rules import DEFAULT_RULES, load_custom_rules

console = Console()


@click.group(invoke_without_command=True)
@click.option("--version", is_flag=True, help="Show version")
@click.pass_context
def main(ctx: click.Context, version: bool) -> None:
    """File Organizer - Automatically organize files by type, date, or custom rules."""
    if version:
        from . import __version__
        console.print(f"file-organizer v{__version__}")
        return
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


@main.command()
@click.argument("path", type=click.Path(exists=True, path_type=Path), default=".")
@click.option("--dry-run", "-n", is_flag=True, help="Show what would be done without moving files")
@click.option("--rules", "-r", type=click.Path(exists=True, path_type=Path), help="Custom rules YAML file")
@click.option("--by-date", is_flag=True, help="Organize by date (year/month) instead of type")
@click.option("--recursive", is_flag=True, help="Process subdirectories recursively")
def organize(path: Path, dry_run: bool, rules: Path | None, by_date: bool, recursive: bool) -> None:
    """Organize files in the given directory."""
    organizer = FileOrganizer(
        rules=load_custom_rules(rules) if rules else DEFAULT_RULES,
        organize_by_date=by_date,
    )

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("Scanning files...", total=None)
        files = organizer.scan(path, recursive=recursive)
        progress.update(task, description=f"Found {len(files)} files", completed=len(files))

        if not files:
            console.print("[yellow]No files to organize[/yellow]")
            return

        if dry_run:
            table = Table(title="Files to be organized (dry run)")
            table.add_column("Source", style="cyan")
            table.add_column("Destination", style="green")
            for src, dst in organizer.plan(files):
                table.add_row(str(src), str(dst))
            console.print(table)
            console.print(f"\n[bold]Total: {len(files)} files would be moved[/bold]")
        else:
            task = progress.add_task("Moving files...", total=len(files))
            moved = 0
            errors = 0
            for src, dst in organizer.plan(files):
                try:
                    organizer.move(src, dst)
                    moved += 1
                except Exception as e:
                    console.print(f"[red]Error moving {src}: {e}[/red]")
                    errors += 1
                progress.advance(task)
            console.print(f"\n[green]Done! Moved: {moved}, Errors: {errors}[/green]")


@main.command()
@click.argument("path", type=click.Path(exists=True, path_type=Path), default=".")
@click.option("--recursive", is_flag=True, help="Scan subdirectories recursively")
def scan(path: Path, recursive: bool) -> None:
    """Scan and show file statistics without organizing."""
    organizer = FileOrganizer(rules=DEFAULT_RULES)
    files = organizer.scan(path, recursive=recursive)

    if not files:
        console.print("[yellow]No files found[/yellow]")
        return

    stats = organizer.get_stats(files)

    table = Table(title=f"File Statistics for {path}")
    table.add_column("Category", style="cyan")
    table.add_column("Count", justify="right", style="green")
    table.add_column("Size", justify="right", style="yellow")

    for cat, data in sorted(stats.items()):
        table.add_row(cat, str(data["count"]), organizer.format_size(data["size"]))

    console.print(table)
    console.print(f"\n[bold]Total: {sum(d['count'] for d in stats.values())} files, {organizer.format_size(sum(d['size'] for d in stats.values()))}[/bold]")


@main.command()
@click.argument("path", type=click.Path(path_type=Path))
def init(path: Path) -> None:
    """Create a default rules configuration file."""
    from .rules import create_default_config
    config_path = path / "file-organizer-rules.yaml"
    create_default_config(config_path)
    console.print(f"[green]Created default rules at {config_path}[/green]")


@main.command()
def categories() -> None:
    """List all available file categories and their extensions."""
    from .rules import DEFAULT_RULES

    table = Table(title="File Categories")
    table.add_column("Category", style="cyan")
    table.add_column("Extensions", style="green")

    for cat, exts in sorted(DEFAULT_RULES.items()):
        table.add_row(cat, ", ".join(sorted(exts)))

    console.print(table)


if __name__ == "__main__":
    main()