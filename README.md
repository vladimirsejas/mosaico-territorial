# Mosaico Territorial

Plataforma aberta e modular para processamento, análise e monitoramento de indicadores territoriais de políticas públicas, com métodos científicos, incerteza estatística, validação de dados e rastreabilidade dos resultados.

> **Status:** início do desenvolvimento. A primeira versão será um motor local e reproduzível de indicadores de mortalidade e sobrevivência. Não é ainda uma plataforma de produção nem um sistema de apoio à decisão.

Visão completa e caminho de entregas: [docs/VISAO.md](docs/VISAO.md).

## Objetivo

Construir uma infraestrutura científica e computacional capaz de transformar bases públicas em indicadores territoriais verificáveis. Cada resultado deverá informar sua fonte, território, período, método, parâmetros, validações e limitações.

## Escopo inicial (MVP)

- Processamento local de dados públicos de mortalidade e população.
- Padronização de códigos territoriais, sexo e grupos etários.
- Cálculo de indicadores de mortalidade e sobrevivência.
- Registro de validações, incerteza e proveniência.
- Exportação de resultados em formatos abertos, começando por Parquet e CSV.
- Execuções reproduzíveis por linha de comando.

O primeiro recorte de desenvolvimento será o estado de São Paulo, com Rio Claro usado como território de referência para testes e conferências.

## Funcionalidades implementadas

- Leitura local de CSV (UTF-8) e Parquet.
- Preservação de códigos territoriais como texto.
- Inspeção de quantidade de linhas, colunas, valores ausentes e linhas duplicadas.
- Validação inicial do formato de códigos municipais IBGE (sete dígitos).
- Manifesto de integridade de arquivos com SHA-256.
- Contrato `Resultado`: valor de um indicador por território e período, com natureza (observado, estimado ou inferido), incerteza, denominador e supressão com motivo. Resultado inválido não é aceito.
- Manifesto de execução: liga arquivos de entrada e saída (com hash), parâmetros, versões das dependências e commit do código.
- Motor de sobrevivência próprio (`motores.sobrevivencia`), validado contra o EXPVIDA nacional (7032/7032 comparações).
- Teste de concordância com referência publicada pelo EXPVIDA: São Paulo, 2022–2024, homens e mulheres.
- CLI para consultar versão, status, inspecionar arquivos e gerar manifestos.

Exemplos:

```powershell
mosaico-territorial version
mosaico-territorial status
mosaico-territorial inspecionar data/raw/municipios.csv
mosaico-territorial manifesto data/raw/municipios.csv
```

## Fora do MVP

Interfaces web, chatbot, IA generativa, microsserviços, API pública, processamento de dados pessoais identificáveis, federação entre instituições e integração simultânea de todos os domínios de políticas públicas.

## Princípios de engenharia

1. **Rigor científico:** métodos documentados, hipóteses explícitas e testes.
2. **Reprodutibilidade:** entradas, parâmetros, versões e saídas rastreáveis.
3. **Transparência:** limitações e dados ausentes não serão escondidos.
4. **Privacidade:** processamento local por padrão; não coletar dados pessoais desnecessários.
5. **Modularidade:** contratos comuns e adaptadores independentes para fontes e domínios.
6. **Simplicidade operacional:** monólito modular Python antes de qualquer distribuição em serviços.

## Estrutura do projeto

```text
src/mosaico_territorial/
  contratos/       # estruturas comuns do domínio
  ingestao/        # leitura local CSV e Parquet
  normalizacao/    # validação de dimensões territoriais
  procedencia/     # hashes e manifestos de arquivos
  cli.py           # interface de linha de comando
  config.py        # configuração de execução
tests/
  unit/
configs/
docs/
```

## Ambiente de desenvolvimento

Requer Python 3.12.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
pytest
ruff check .
```

## Situação

O repositório está na fase de fundação. A leitura e a inspeção de arquivos já existem. O motor de sobrevivência próprio e sua validação contra o EXPVIDA (estadual e nacional) foram implementados, assim como a normalização de códigos, períodos e geometrias; a ingestão bruta específica do SIM/POPSVS, a normalização demográfica completa e a validação municipal ainda precisam ser implementadas. Nenhum indicador deve ser considerado validado apenas por estar disponível no software.

## Licença

MIT. Consulte [LICENSE](LICENSE).
