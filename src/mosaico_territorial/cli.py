"""Interface de linha de comando do Mosaico Territorial."""

import json
from pathlib import Path
from typing import Annotated

import typer

from mosaico_territorial import __version__
from mosaico_territorial.ingestao import inspecionar_tabela, ler_tabela
from mosaico_territorial.procedencia import criar_manifesto_arquivo

ArquivoEntrada = Annotated[
    Path,
    typer.Argument(exists=True, readable=True, dir_okay=False, help="Arquivo CSV ou Parquet."),
]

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


@app.command()
def inspecionar(arquivo: ArquivoEntrada) -> None:
    """Inspeciona estrutura, valores ausentes e duplicatas de CSV ou Parquet."""
    tabela = ler_tabela(arquivo)
    resumo = inspecionar_tabela(tabela)
    typer.echo(json.dumps(resumo, ensure_ascii=False, indent=2))


@app.command()
def manifesto(arquivo: ArquivoEntrada) -> None:
    """Gera manifesto JSON de integridade para um arquivo."""
    registro = criar_manifesto_arquivo(arquivo)
    typer.echo(registro.model_dump_json(indent=2))


if __name__ == "__main__":
    app()
