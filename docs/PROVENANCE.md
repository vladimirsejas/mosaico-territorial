# Proveniência e integridade

O primeiro componente de proveniência registra a identidade física de cada arquivo utilizado: nome, tamanho em bytes, SHA-256, caminho relativo opcional, data do registro e versão do software.

O hash é calculado em blocos, sem carregar o arquivo inteiro na memória. Ele permite verificar se o conteúdo de um arquivo mudou; não prova que a fonte é verdadeira, completa ou metodologicamente adequada.

## Exemplo

```python
from mosaico_territorial.procedencia import criar_manifesto_arquivo

manifesto = criar_manifesto_arquivo(
    "data/raw/sim.csv",
    caminho_relativo="data/raw/sim.csv",
)
print(manifesto.model_dump_json(indent=2))
```

## Limites

Este manifesto ainda não registra parâmetros de análise, versões de dependências, commit Git, regras de exclusão, resultados derivados ou validações científicas. Esses elementos serão adicionados ao manifesto de execução quando o pipeline estiver definido.
