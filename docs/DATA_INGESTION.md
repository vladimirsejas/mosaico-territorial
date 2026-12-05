# Ingestão local de dados

## Formatos iniciais

A primeira versão aceita arquivos CSV em UTF-8 e Parquet. A leitura é local e não envia dados para serviços externos.

## Preservação de identificadores

Códigos territoriais são identificadores, não quantidades. Portanto, não devem ser convertidos automaticamente para inteiros: zeros à esquerda podem fazer parte da representação do código.

O leitor preserva como texto as colunas conhecidas `CODMUN`, `COD_MUN`, `CO_MUN`, `MUNIC_RES`, `CODIGO_MUNICIPIO`, `codigo_municipio` e `cod_mun`. Outros campos identificadores podem ser informados explicitamente com `colunas_codigo`.

## Exemplo

```python
from mosaico_territorial.ingestao import inspecionar_tabela, ler_tabela

dados = ler_tabela(
    "data/raw/municipios.csv",
    colunas_codigo=["codigo_local"],
)
resumo = inspecionar_tabela(dados)
print(resumo)
```

## Limites atuais

- O leitor não interpreta regras de negócio nem classifica causas de morte.
- Não corrige códigos inválidos nem preenche dados ausentes.
- Não presume que uma linha representa um óbito ou uma pessoa.
- Não converte automaticamente datas, idades ou quantidades.
- Arquivos grandes serão tratados em uma etapa posterior com leitura particionada e avaliação de memória.

A validação semântica será implementada separadamente da leitura física dos arquivos.
