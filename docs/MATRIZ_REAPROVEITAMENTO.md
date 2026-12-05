# Matriz de reaproveitamento

Inventário do que existe nos projetos anteriores e do destino de cada peça no Mosaico
Territorial. Regra: conhecimento e método são reaproveitados; código e dados só entram depois
de redesenho e de a procedência estar clara. O mosaico-sus não é tocado.

Estados usados: **código** (módulo existe), **teste escrito** (há arquivo de teste; não
executado nesta matriz), **documentado** (há texto de método ou procedência), **proposto**
(apenas ideia). Esta matriz foi feita lendo a lista de arquivos e o início de cada módulo; os
módulos não foram auditados linha a linha.

## MISM3 (C:\MISM3), núcleo territorial de Rio Claro

| Peça | Arquivo | Estado | Destino no Mosaico Territorial |
|---|---|---|---|
| Setores censitários e bairros | pipeline/setores.py | código, teste escrito | Modelo territorial: unidade setor e hierarquia setor, bairro, município |
| Indicadores por setor | pipeline/territorio.py, territorial_indicadores.py | código, teste escrito, documentado | Motor de acesso e cobertura |
| Distância ao serviço mais próximo | pipeline/exposicao_distancia.py | código, teste escrito | Motor de acesso a serviços (faixas de distância, quantis ponderados) |
| Qualidade geográfica | pipeline/qualidade_geografica.py | código, teste escrito | Camada de qualidade espacial: validar geometria, topologia e correspondência |
| Auditoria de centroides | pipeline/auditoria_centroides.py | código, teste escrito | Qualidade espacial: ponto representativo interno e seu impacto |
| Índice CEP a partir do CNEFE | pipeline/indice_cep.py | código, teste escrito | Geocodificação com raio de incerteza, sem dado pessoal |
| Privacidade territorial | pipeline/privacidade_territorial.py | código, teste escrito | Supressão fail-closed, regra comum a todos os domínios |
| Catálogo de serviços | pipeline/servicos.py | código, teste escrito | Cadastro de equipamentos com origem marcada por registro |
| Limite municipal | pipeline/limite_municipal.py | código, teste escrito | Adaptador IBGE de malha |
| Proveniência de referência | dados/referencia_ibge/PROVENIENCIA.txt | documentado | Modelo de procedência: SHA-256 das origens e verificações medidas |

Dados geográficos presentes na pasta: setores IBGE 2022 de Rio Claro (408 setores, sem
contagens), contorno municipal 2025, CNEFE de Rio Claro, agregados do Censo por CEP, tabelas do
CNES (competência 08/2026) e do Censo Escolar 2025. Todos são fontes públicas; entram no
Mosaico Territorial por adaptadores que baixam da origem, e não por cópia de arquivos.

## Ciranda (C:\ciranda-nacional)

| Peça | Arquivo | Estado | Destino |
|---|---|---|---|
| Catálogo federável, manifesto, actor, outbox | ciranda/seguir.py, servico.py, publicar.py, instancia.py | código | Permanece no Ciranda. O Mosaico Territorial pode, no futuro, consumir catálogos publicados por ele, sem depender dele |
| Cadeia de dados públicos (SIH, SIA, SIM, CNES, população, centros) | MISM2/etl/ (citado em FONTES_DOS_DADOS.md) | documentado | Adaptadores de fonte |
| Distância de município a hospitais habilitados | páginas "Onde ser atendida" | código | Motor de acesso a serviços |
| Áreas de USF | MISM 1/ | origem dos polígonos não registrada | Só o método de ligar endereço e área; arquivos aguardam origem |

A Ciranda é um projeto independente, com missão própria: federação e intercâmbio de catálogos e evidências públicas, com procedência. O Mosaico Territorial não a incorpora nem depende dela. Não há evidência de motor cartográfico próprio na Ciranda, e a interoperabilidade entre instâncias externas ainda precisa ser demonstrada.

## EXPVIDA

| Peça | Estado | Destino |
|---|---|---|
| Tábua de vida e e0 | implementado no Mosaico Territorial (motores/sobrevivencia.py), validado contra a referência para São Paulo e microrregião de Rio Claro | Motor de sobrevivência |
| Decomposição por causa e idade | método no EXPVIDA, não portado | Motor de sobrevivência, fase posterior |

## AGRONEXO

Dados públicos de Rio Claro já coletados (IBGE, Conab, INMET, cardápios). Estado: coletado,
sem motor. Destino: segundo domínio, no contrato `Resultado`.

## Lacunas conhecidas

Leitura de SIM e POPSVS brutos; validação municipal de Rio Claro (só há saídas do EXPVIDA por
microrregião); origem dos polígonos de USF; geometria dos itinerários de ônibus (só PDFs).

## Ordem de aproveitamento

1. Modelo territorial (setor, bairro, município; CEP e CNEFE) a partir de MISM3.
2. Qualidade espacial e privacidade territorial como camadas comuns.
3. Motor de acesso a serviços (CNES, escolas, distância, população por setor).
4. Primeiro resultado integrado de Rio Claro no contrato `Resultado`.
