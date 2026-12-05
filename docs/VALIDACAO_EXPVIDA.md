# Validação cruzada com o EXPVIDA

> **Nota histórica.** As seções abaixo descrevem a primeira validação, feita quando o cálculo vinha do Mosaico-SUS 0.10.2. Essa dependência foi removida: o cálculo agora é do motor próprio (`motores.sobrevivencia`), validado contra o EXPVIDA em São Paulo e no Brasil (ver seção nacional ao final). O texto original é mantido por rastreabilidade.


## Objetivo

Verificar se o Mosaico Territorial consegue consumir o cálculo do Mosaico-SUS e
registrar o resultado no contrato comum `Resultado`, reproduzindo um valor já
publicado pelo EXPVIDA.

## Caso de referência

- Território: estado de São Paulo (código IBGE 35).
- Período: 2022–2024.
- Indicador: expectativa de vida ao nascer (`e0`).
- Estratificação: homens e mulheres, separadamente.
- Faixas etárias: 0, 1–4, 5–9, ..., 75–79 e 80+.
- Entradas: óbitos e pessoas-ano agregados por faixa etária, extraídos do conjunto
  de validação do Mosaico-SUS, originalmente publicado pelo EXPVIDA.
- Motor de cálculo: Mosaico-SUS 0.10.2, fixado no commit
  `fd8797e6c13f4bdf7780d4ae2c6e4ff21b944636`.
- Tolerância: `0.000051` ano, para acomodar o arredondamento a quatro casas da
  referência publicada.

## Resultado esperado

| Sexo | EXPVIDA e0 (anos) |
|---|---:|
| Homens | 73.4837 |
| Mulheres | 79.8981 |

O teste recalcula esses valores no Mosaico Territorial usando
`motores.sobrevivencia.esperanca_vida_com_incerteza`. O intervalo de 95% é recalculado com 200 simulações
de Poisson e semente fixa; o teste de concordância numérica incide sobre a
estimativa pontual, não sobre a igualdade dos intervalos, pois a referência
publicada usa uma configuração de simulação própria.

## O que esta validação demonstra

1. O Mosaico Territorial consegue chamar o Mosaico-SUS sem copiar suas fórmulas.
2. O resultado calculado pode ser convertido para o contrato comum, com território,
   período, sexo, fontes, método, versão e intervalo de incerteza.
3. A estimativa pontual reproduz o valor de referência do EXPVIDA dentro da
   tolerância de arredondamento.
4. Dados insuficientes de pessoas-ano produzem resultado suprimido, sem fabricar
   um valor.

## Limites da validação

Este é um teste de integração e concordância matemática com dados já agregados.
**Não** valida a ingestão bruta dos arquivos SIM/POPSVS, a extração de registros,
a cobertura municipal, nem a equivalência de intervalos de incerteza. Também não
valida ainda o recorte municipal de Rio Claro. Essas etapas exigem a execução
com os arquivos de entrada locais e seus manifestos de proveniência.

## Origem dos dados e do método

- EXPVIDA: `piloto_expectativa.py`, commit
  `3c753c08070003c4bfcfabe0dce848b78a0a02ae`.
- Mosaico-SUS: `tests/test_validacao_offline.py`,
  `tests/expvida_obitos_por_idade_uf_brasil.csv` e
  `tests/expvida_indicadores_uf_brasil.csv`, commit
  `fd8797e6c13f4bdf7780d4ae2c6e4ff21b944636`.


## Execução verificada

- CI: execução 22, concluída com sucesso.
- Commit testado: `37cf70a2b415c9e6d3dc205711e5f98b5c5d02bb`.
- Qualidade: Ruff aprovado.
- Testes: **48 aprovados**, em 0,90 segundo.
- Testes de integração novos: 4 aprovados (homens, mulheres, supressão por pessoas-ano inválidas e manifesto de execução).

A aprovação confirma que as duas estimativas pontuais foram reproduzidas dentro da tolerância definida e que o manifesto consegue registrar hashes das entradas e da saída, parâmetros, versões de dependências e commit Git.

## Segunda validação: microrregião de Rio Claro (dados reais)

Além do caso agregado de São Paulo, o Mosaico Territorial recalcula a expectativa de vida da
**Microrregião de Rio Claro (código IBGE 35026)** a partir de óbitos e pessoas-ano por faixa
etária, nos seis períodos do EXPVIDA (2000-2004, 2005-2009, 2010-2014, 2015-2019, 2020-2021
e 2022-2024) e para os dois sexos: 12 estimativas.

Resultado: as 12 estimativas pontuais reproduzem o EXPVIDA dentro de 0,000051 ano (maior
diferença observada: 0,00005 ano, compatível com o arredondamento a quatro casas da referência).
Os dados de entrada estão em `tests/fixtures/expvida_microrregiao_rio_claro_taxas.csv` e a
referência em `tests/fixtures/expvida_microrregiao_rio_claro_referencia.csv`, ambos extraídos
das saídas públicas do EXPVIDA (`BRASIL_taxas_por_idade.csv` e `BRASIL_microrregioes.csv`).

Limite: esta validação confirma o **cálculo** sobre dados já agregados por faixa etária. Ela não
valida a leitura dos arquivos brutos do SIM e da população, que continua pendente. O município
de Rio Claro isolado (código 354390) não entra nesta comparação porque as saídas públicas do
EXPVIDA trazem, para município, apenas o total de óbitos e pessoas-ano, sem a divisão por faixa
etária que o cálculo exige.

## Validação nacional do motor de sobrevivência (05/12/2026)

O script `scripts/validar_expvida_nacional.py` recalcula o e0 de todas as 558 microrregiões, dos 27 estados e do Brasil, em 6 períodos e para os dois sexos, a partir de `BRASIL_taxas_por_idade.csv`, e compara com o e0 publicado pelo EXPVIDA. Resultado: 7.032 de 7.032 comparações dentro de 0,000051 ano (diferença máxima de 0,00005, que é o arredondamento em 4 casas). Em 3 casos, de uma microrregião instável, nem o EXPVIDA nem o motor produzem valor, e isso foi contado como concordância. Os arquivos do EXPVIDA não são versionados aqui (têm vários MB); o script recebe o caminho da pasta. Esta validação cobre o valor pontual de e0; os intervalos de incerteza usam outro gerador de números aleatórios e não são idênticos aos da referência.
