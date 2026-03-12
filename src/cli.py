#!/usr/bin/env python3
"""Interface CLI para DJ Playlist Automator."""

import sys
from pathlib import Path
import click
from rich.console import Console
from rich.progress import (
    Progress,
    SpinnerColumn,
    BarColumn,
    TextColumn,
    TimeRemainingColumn,
)
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint
import structlog

from utils.config import ConfigRepository
from utils.logger import setup_logging
from utils.exceptions import DJDownloaderError, ConfigurationError
from utils.error_messages import format_download_error
from core.processor import PlaylistProcessor

console = Console()
logger = structlog.get_logger()


# Banner ASCII
BANNER = """
[bold cyan]
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   🎧  DJ PLAYLIST AUTOMATOR  🎧                              ║
║                                                              ║
║   Spotify → Download → Analyze → Tag → Organize             ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
[/bold cyan]
"""


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """DJ Playlist Automator - Automatize seu workflow de DJ!
    
    Baixa, analisa BPM/Key e organiza playlists do Spotify.
    """
    pass


@cli.command()
@click.argument("playlist_url")
@click.option(
    "--format",
    type=click.Choice(["mp3", "flac", "both"], case_sensitive=False),
    default="mp3",
    help="Formato de áudio de saída",
)
@click.option(
    "--output-dir",
    type=click.Path(path_type=Path),
    default=None,
    help="Diretório de destino",
)
@click.option("--no-zip", is_flag=True, help="Não criar arquivo ZIP")
@click.option("--skip-analysis", is_flag=True, help="Pular análise de áudio (mais rápido)")
@click.option("--verbose", "-v", is_flag=True, help="Modo verbose (debug)")
@click.option("--yes", "-y", is_flag=True, help="Aceitar todas as confirmações automaticamente")
def process(
    playlist_url: str,
    format: str,
    output_dir: Path,
    no_zip: bool,
    skip_analysis: bool,
    verbose: bool,
    yes: bool,
):
    """Processa playlist do Spotify.
    
    PLAYLIST_URL: URL ou URI da playlist do Spotify
    
    Exemplos:
    
      djdownloader process "https://open.spotify.com/playlist/..."
      
      djdownloader process spotify:playlist:37i9dQZF1DX... --format flac
      
      djdownloader process <url> --output-dir ~/Music/DJ --no-zip
    """
    # Mostra banner
    console.print(BANNER)

    try:
        # Carrega configuração
        config = ConfigRepository()

        # Setup logging
        log_level = "DEBUG" if verbose else config.log_level
        setup_logging(log_level, config.log_file, config.log_format)

        # Override config com argumentos CLI
        if output_dir:
            config._default_output_dir = output_dir
        if no_zip:
            config._create_zip = False

        # Valida credenciais
        try:
            config.validate_spotify_credentials()
        except ConfigurationError as e:
            console.print(f"[bold red]❌ Erro de Configuração:[/bold red]\n")
            console.print(str(e))
            console.print("\n[yellow]Dica:[/yellow] Execute 'djdownloader config setup' para configurar")
            sys.exit(1)

        # Mostra informações
        console.print(f"[bold]📋 Playlist:[/bold] {playlist_url}")
        console.print(f"[bold]📁 Destino:[/bold] {config.default_output_dir}")
        console.print(f"[bold]🎵 Formato:[/bold] {format.upper()}")
        console.print(f"[bold]🔍 Análise:[/bold] {'Desabilitada' if skip_analysis else config.analysis_mode}")
        console.print()

        # Inicializa processor
        with console.status("[bold green]Inicializando sistema..."):
            processor = PlaylistProcessor(config)

        # Progress tracking
        progress_data = {"download": 0, "process": 0}

        def progress_callback(stage, current, total):
            progress_data[stage] = (current, total)

        # Processa playlist
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeRemainingColumn(),
            console=console,
        ) as progress:
            
            task = progress.add_task("[cyan]Processando playlist...", total=100)

            result = processor.process(
                playlist_url=playlist_url,
                progress_callback=progress_callback,
                skip_analysis=skip_analysis,
            )

            progress.update(task, completed=100)

        # Mostra resultados
        console.print()
        _display_results(result)

        # Salva log de falhas se houver (com mensagens de erro amigáveis)
        if result.failed_tracks:
            failed_log = config.default_output_dir / "failed_tracks.txt"
            with open(failed_log, "w", encoding="utf-8") as f:
                f.write("TRACKS QUE FALHARAM\n")
                f.write("=" * 80 + "\n\n")
                for failed in result.failed_tracks:
                    friendly_error = format_download_error(failed.error_message)
                    stage_label = {
                        "download": "download",
                        "processing": "processamento (análise/tag/organização)",
                    }.get(failed.stage, failed.stage)
                    f.write(f"❌ {failed.track_info.artist} - {failed.track_info.title}\n")
                    f.write(f"   Estágio: {stage_label}\n")
                    f.write(f"   Erro: {friendly_error}\n\n")

            console.print(f"[yellow]⚠️  Log de falhas salvo em: {failed_log}[/yellow]")

        console.print()
        console.print("[bold green]✅ Processamento concluído![/bold green] 🎉")

        sys.exit(0)

    except DJDownloaderError as e:
        console.print(f"\n[bold red]❌ Erro:[/bold red] {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        console.print("\n\n[yellow]⚠️  Operação cancelada pelo usuário[/yellow]")
        sys.exit(130)
    except Exception as e:
        console.print(f"\n[bold red]❌ Erro inesperado:[/bold red] {e}")
        if verbose:
            import traceback
            console.print(traceback.format_exc())
        sys.exit(1)


@cli.group()
def config():
    """Comandos de configuração."""
    pass


@config.command(name="setup")
def config_setup():
    """Wizard de configuração inicial."""
    console.print(BANNER)
    console.print("[bold]🔧 Configuração Inicial[/bold]\n")

    console.print("Este assistente irá configurar suas credenciais do Spotify.\n")

    # Verifica se .env existe
    env_file = Path(".env")
    if env_file.exists():
        console.print("[yellow]⚠️  Arquivo .env já existe.[/yellow]")
        if not click.confirm("Deseja sobrescrever?"):
            console.print("[cyan]Configuração cancelada.[/cyan]")
            return

    # Solicita credenciais
    console.print("[bold]Obtenha suas credenciais em:[/bold]")
    console.print("🔗 https://developer.spotify.com/dashboard\n")

    client_id = click.prompt("Spotify Client ID", type=str)
    client_secret = click.prompt("Spotify Client Secret", type=str, hide_input=True)

    # Cria .env (Redirect URI obrigatório para OAuth/playlists)
    env_content = f"""# Spotify API Credentials
SPOTIFY_CLIENT_ID={client_id}
SPOTIFY_CLIENT_SECRET={client_secret}
# Adicione este mesmo valor em Dashboard > Edit Settings > Redirect URIs
SPOTIFY_REDIRECT_URI=http://127.0.0.1:9090

# Processing Options
DEFAULT_FORMAT=mp3
DEFAULT_OUTPUT_DIR=./output
MAX_PARALLEL_DOWNLOADS=5
ANALYSIS_MODE=balanced

# Logging
LOG_LEVEL=INFO
LOG_FILE=djdownloader.log
"""

    with open(env_file, "w") as f:
        f.write(env_content)

    console.print("\n[bold green]✅ Configuração salva em .env[/bold green]")
    console.print("\n[cyan]Execute 'djdownloader config test' para testar as credenciais[/cyan]")


@config.command(name="test")
def config_test():
    """Testa credenciais e token OAuth do Spotify."""
    console.print(BANNER)
    console.print("[bold]🔍 Testando Credenciais[/bold]\n")

    try:
        from spotify.client import SpotifyClient

        config_repo = ConfigRepository()
        config_repo.validate_spotify_credentials()

        with console.status("[bold green]Testando conexão (OAuth)..."):
            client = SpotifyClient(
                client_id=config_repo.spotify_client_id,
                client_secret=config_repo.spotify_client_secret,
                redirect_uri=config_repo.spotify_redirect_uri,
                cache_path=config_repo.spotify_token_cache_path,
            )

        console.print("[bold green]✅ Credenciais e token OAuth válidos![/bold green]")
        console.print(f"\n[cyan]Client ID:[/cyan] {config_repo.spotify_client_id[:10]}...")
        console.print("[dim]Você pode usar 'djdownloader process <url_playlist>'[/dim]")

    except Exception as e:
        console.print(f"[bold red]❌ Erro:[/bold red] {e}")
        if "token" in str(e).lower() or "oauth" in str(e).lower():
            console.print("\n[yellow]Execute 'djdownloader spotify login' para fazer login no Spotify[/yellow]")
        else:
            console.print("\n[yellow]Execute 'djdownloader config setup' para reconfigurar[/yellow]")
        sys.exit(1)


@cli.group()
def spotify():
    """Comandos relacionados ao Spotify (login OAuth)."""
    pass


@spotify.command(name="login")
def spotify_login():
    """Abre o navegador para login no Spotify (necessário para acessar playlists)."""
    console.print(BANNER)
    console.print("[bold]🔐 Login no Spotify (OAuth)[/bold]\n")

    config_repo = ConfigRepository()
    try:
        from spotipy.oauth2 import SpotifyOAuth
        from spotify.client import SPOTIFY_PLAYLIST_SCOPES

        config_repo.validate_spotify_credentials()

        cache_path = config_repo.spotify_token_cache_path
        cache_path.parent.mkdir(parents=True, exist_ok=True)

        auth_manager = SpotifyOAuth(
            client_id=config_repo.spotify_client_id,
            client_secret=config_repo.spotify_client_secret,
            redirect_uri=config_repo.spotify_redirect_uri,
            scope=SPOTIFY_PLAYLIST_SCOPES,
            cache_path=str(cache_path),
        )
        # Sem token em cache: abre o browser e inicia servidor local para receber o redirect
        token_info = auth_manager.get_access_token(check_cache=True)
        if not token_info:
            console.print("[bold red]❌ Não foi possível obter o token.[/bold red]")
            console.print("Verifique se o Redirect URI no Dashboard é: " + config_repo.spotify_redirect_uri)
            sys.exit(1)

        console.print("[bold green]✅ Login concluído![/bold green]")
        console.print("\n[cyan]Agora você pode usar:[/cyan] djdownloader process <url_da_playlist>")

    except Exception as e:
        err_msg = str(e).lower()
        console.print(f"[bold red]❌ Erro no login:[/bold red] {e}")
        if "redirect" in err_msg or "invalid_client" in err_msg:
            console.print("\n[bold]Redirect URI deve ser IGUAL no .env e no Spotify Dashboard:[/bold]")
            console.print(f"  [cyan]{config_repo.spotify_redirect_uri}[/cyan]")
            console.print("\n[dim]• No Dashboard: https://developer.spotify.com/dashboard → seu app → Edit Settings[/dim]")
            console.print("[dim]• Em 'Redirect URIs' adicione a linha acima (copie e cole, sem barra no final)[/dim]")
            console.print("[dim]• Use 127.0.0.1 e não localhost; use http (não https)[/dim]")
        else:
            console.print("\n[yellow]Dica:[/yellow] Redirect URI no Dashboard deve ser exatamente:")
            console.print(f"  [cyan]{config_repo.spotify_redirect_uri}[/cyan]")
        sys.exit(1)


@config.command(name="show")
def config_show():
    """Mostra configuração atual."""
    console.print(BANNER)
    console.print("[bold]⚙️  Configuração Atual[/bold]\n")

    try:
        config_repo = ConfigRepository()
        summary = config_repo.get_summary()

        # Cria tabela
        table = Table(show_header=True, header_style="bold cyan")
        table.add_column("Seção", style="cyan")
        table.add_column("Configuração", style="green")
        table.add_column("Valor", style="yellow")

        for section, values in summary.items():
            for key, value in values.items():
                table.add_row(section.upper(), key, str(value))

        console.print(table)

    except Exception as e:
        console.print(f"[bold red]❌ Erro ao carregar configuração:[/bold red] {e}")
        sys.exit(1)


def _display_results(result):
    """Exibe resultados do processamento."""
    console.print()
    console.print(Panel.fit(
        "[bold]📊 RESUMO DO PROCESSAMENTO[/bold]",
        border_style="cyan"
    ))
    console.print()

    # Estatísticas
    stats_table = Table(show_header=False, box=None, padding=(0, 2))
    stats_table.add_row("✅ [green]Sucesso:[/green]", f"[bold]{len(result.successful_tracks)}[/bold] tracks")
    stats_table.add_row("❌ [red]Falhas:[/red]", f"[bold]{len(result.failed_tracks)}[/bold] tracks")
    stats_table.add_row("📊 [cyan]Taxa:[/cyan]", f"[bold]{result.success_percentage:.1f}%[/bold]")
    
    if result.successful_tracks:
        stats_table.add_row("🎵 [yellow]BPM Médio:[/yellow]", f"[bold]{result.average_bpm:.0f}[/bold]")
    
    stats_table.add_row("⏱️  [blue]Tempo:[/blue]", f"[bold]{result.total_duration_seconds:.1f}s[/bold]")
    
    console.print(stats_table)
    console.print()

    # Output
    if result.output_path:
        console.print(f"[bold cyan]📁 Output:[/bold cyan] {result.output_path}")
    
    if result.zip_path:
        size_mb = result.zip_path.stat().st_size / (1024 * 1024)
        console.print(f"[bold cyan]📦 ZIP:[/bold cyan] {result.zip_path} ({size_mb:.1f} MB)")


def main():
    """Entry point principal."""
    cli()


if __name__ == "__main__":
    main()
