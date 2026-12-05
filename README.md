# Mosaico Territorial

Plataforma aberta e modular para processamento, análise e monitoramento de indicadores territoriais de políticas públicas, com métodos científicos, incerteza estatística, validação de dados e rastreabilidade dos resultados.

> **Status:** início do desenvolvimento. A primeira versão será um motor local e reproduzível de indicadores de mortalidade e sobrevivência. Não é ainda uma plataforma de produção nem um sistema de apoio à decisão.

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
  cli.py           # interface de linha de comando
  config.py        # configuração de execução
  __init__.py
tests/
  unit/
configs/
docs/
```

## Ambiente de desenvolvimento

Requer Python 3.12 ou superior dentro da série 3.x suportada pelo projeto.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
pytest
```

## Situação

O repositório está na fase de fundação. Os contratos e a CLI iniciais serão evoluídos antes da implementação dos pipelines científicos. Nenhum indicador deve ser considerado validado apenas por estar disponível no software.

## Licença

MIT. Consulte [LICENSE](LICENSE).
