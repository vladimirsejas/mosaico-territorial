"""Compara dois lotes de certificados e diz se a reexecução reproduziu o conteúdo científico.

Uso: python scripts/verificar_reexecucao.py CERTIFICADOS_A.jsonl CERTIFICADOS_B.jsonl

Cada linha é um CertificadoTerritorial. A comparação usa o identificador científico (sem
commit, comando nem ambiente) e, se diferir, lista os campos que mudaram. Sai com 0 se tudo
foi reproduzido.
"""

import json
import sys
from pathlib import Path

from mosaico_territorial.contratos.certificado import CertificadoTerritorial


def ler(caminho: Path) -> dict[tuple[str, str | None, str], CertificadoTerritorial]:
    certs = {}
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        c = CertificadoTerritorial.model_validate(json.loads(linha))
        certs[(c.territorio_codigo, c.sexo, c.periodo)] = c
    return certs


def diferencas(a: dict, b: dict, prefixo: str = "") -> list[str]:
    achados = []
    for chave in sorted(set(a) | set(b)):
        va, vb = a.get(chave), b.get(chave)
        caminho = f"{prefixo}{chave}"
        if isinstance(va, dict) and isinstance(vb, dict):
            achados += diferencas(va, vb, caminho + ".")
        elif va != vb:
            achados.append(caminho)
    return achados


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    a, b = ler(Path(sys.argv[1])), ler(Path(sys.argv[2]))
    faltam = set(a) ^ set(b)
    iguais = [k for k in a.keys() & b.keys()
              if a[k].identificador_cientifico() == b[k].identificador_cientifico()]
    mudaram = [k for k in a.keys() & b.keys() if k not in set(iguais)]
    print(f"certificados: A={len(a)} B={len(b)} | so em um lado: {len(faltam)} | "
          f"mesmo conteudo cientifico: {len(iguais)} | diferentes: {len(mudaram)}")
    for k in mudaram[:5]:
        campos = diferencas(a[k].model_dump(mode="json"), b[k].model_dump(mode="json"))
        print(" ", k, "->", ", ".join(campos))
    return 0 if not faltam and not mudaram else 1


if __name__ == "__main__":
    raise SystemExit(main())
