"""Rich guided terminal interface."""

from argparse import Namespace
from pathlib import Path


def guided_arguments(args: Namespace, audio_formats: tuple[str, ...], video_formats: tuple[str, ...]) -> Namespace:
    from rich import box
    from rich.console import Console
    from rich.panel import Panel
    from rich.prompt import Confirm, IntPrompt, Prompt
    from rich.table import Table

    console = Console()
    console.print()
    console.print(Panel.fit(
        "[bold white]▶  YouTube Downloader[/bold white]\n"
        "[cyan]Video and audio, right from your terminal[/cyan]",
        border_style="bright_red",
        padding=(1, 5),
    ))
    console.print("[dim]Only download content you have permission to use.[/dim]\n")

    args.url = Prompt.ask("[bold cyan]YouTube URL[/bold cyan]").strip()
    while not args.url:
        console.print("[red]Please enter a URL.[/red]")
        args.url = Prompt.ask("[bold cyan]YouTube URL[/bold cyan]").strip()

    choices = {
        1: ("mp4", "MP4 video", "Most devices"),
        2: ("mp3", "MP3 audio", "Music and podcasts"),
        3: ("webm", "WebM video", "Web and Linux"),
        4: ("m4a", "M4A audio", "Compact audio"),
        5: ("flac", "FLAC audio", "Lossless music"),
        6: ("opus", "Opus audio", "Efficient audio"),
        7: ("wav", "WAV audio", "Uncompressed audio"),
    }
    table = Table(title="Choose a format", box=box.ROUNDED, border_style="cyan")
    table.add_column("Number", justify="center", style="bold bright_red")
    table.add_column("Format", style="bold")
    table.add_column("Best for", style="dim")
    for number, (_, label, description) in choices.items():
        table.add_row(str(number), label, description)
    console.print(table)
    selected = IntPrompt.ask(
        "[bold cyan]Format number[/bold cyan]",
        choices=[str(number) for number in choices],
        default=1,
    )
    args.format = choices[selected][0]

    if args.format in video_formats:
        qualities = {1: None, 2: 360, 3: 480, 4: 720, 5: 1080, 6: 1440, 7: 2160}
        selected_quality = IntPrompt.ask(
            "[bold cyan]Quality[/bold cyan] [dim](1=best, 2=360p, 3=480p, 4=720p, 5=1080p, 6=1440p, 7=2160p)[/dim]",
            choices=[str(number) for number in qualities],
            default=1,
        )
        args.quality = qualities[selected_quality]

    default_folder = Path.home() / ("Music" if args.format in audio_formats else "Videos")
    args.output = Path(Prompt.ask("[bold cyan]Save to[/bold cyan]", default=str(default_folder))).expanduser()
    args.playlist = Confirm.ask("[bold cyan]Download the complete playlist?[/bold cyan]", default=False)
    args.subtitles = Confirm.ask("[bold cyan]Download subtitles?[/bold cyan]", default=False)

    summary = Table.grid(padding=(0, 2))
    summary.add_column(style="bold cyan")
    summary.add_column(style="white")
    summary.add_row("Format", args.format.upper())
    if args.quality:
        summary.add_row("Quality", f"up to {args.quality}p")
    summary.add_row("Folder", str(args.output))
    summary.add_row("Playlist", "Yes" if args.playlist else "No")
    summary.add_row("Subtitles", "Yes" if args.subtitles else "No")
    console.print(Panel(summary, title="[bold]Ready to download[/bold]", border_style="green"))

    if not Confirm.ask("[bold green]Start now?[/bold green]", default=True):
        console.print("[yellow]Download cancelled.[/yellow]")
        raise SystemExit(0)
    console.print("\n[bold green]Starting download…[/bold green]\n")
    return args


def print_success(output: Path) -> None:
    from rich.console import Console
    from rich.panel import Panel

    Console().print(Panel.fit(
        f"[bold green]✓ Download complete[/bold green]\n[dim]{output.expanduser().resolve()}[/dim]",
        border_style="green",
    ))
