"""Interface de linha de comando do Mosaico Territorial."""

from typing import Annotated

import typer

from mosaico_territorial import __version__

app = typer.Typer(
    name="mosaico-territorial",
    help="Processamento reproduzível de indicadores territoriais.",
    no_args_is_help=True,
)


@app.command()
def version() -> None:
    """Exibe a versão instalada."""
    typer.echo(f"Mosaico Territorial {__version__}")


@app.command()
def status() -> None:
    """Exibe o estágio atual do projeto."""
    typer.echo("Status: fundação do projeto")
    typer.echo("MVP: mortalidade e sobrevivência territorial")
    typer.echo("Execução: local")


if __name__ == "__main__":
    app()
