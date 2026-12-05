# Anterioridade: o que já existe e onde o Mosaico Territorial pode ser original

Pesquisa inicial de 05/12/2026, feita com busca na web. É um primeiro mapeamento, não uma
revisão sistemática: serve para não afirmar ineditismo sem checar. Ainda falta busca em bases
de artigos (Scopus, Web of Science, SciELO) e em repositórios de código antes de qualquer
afirmação de originalidade em artigo ou edital.

## Conferido

- **OECD, "Data Spaces between Co-ordination Challenges, Financial Viability and Public
  Policy"**: existe; usa 235 iniciativas do radar da IDSA em fevereiro de 2026; conclui que
  poucas atingiram viabilidade operacional. (O número exato de iniciativas em operação não foi
  confirmado nos trechos lidos.) Lição para o Ciranda: tecnologia federada não basta; é preciso
  um problema que faça instituições participarem.
- **Global Statistical Geospatial Framework, 2ª edição**: endossada pelo UN-GGIM em agosto de
  2025 e pela Comissão de Estatística da ONU em março de 2026.

## Já existe e é próximo do núcleo "acesso a serviços"

- **r5r, accessibility (IPEA), tracc, access (PySAL), aceso**: cálculo de acessibilidade e de
  métricas de desigualdade (Palma, Theil, índice de concentração), com dados abertos.
- **UrbanIneq** (Andaluzia, Espanha): plataforma aberta que recupera, integra e analisa dados
  urbanos por seção censitária, com acessibilidade a unidades de saúde e áreas verdes. É o
  concorrente conceitual mais próximo encontrado.
- **GeoCNES** (Brasil, Ciência & Saúde Coletiva): mapas de estabelecimentos do CNES por
  município, com geocodificação e dados do Censo.
- **Mapa de equipes e unidades da atenção primária** (Brasil, SciELO): usa SISAB, CNES, IBGE e
  riscos geológicos.
- **Small area estimation**: pacotes consolidados em R (emdi, entre outros) e trabalhos do
  Eurostat.
- Brasil: Infraestrutura Nacional de Dados e INDE/DBDG (catálogos e geoserviços oficiais;
  não pesquisados aqui).

## Consequência

Medir acesso a serviços e desigualdade espacial, sozinho, não é novidade. A contribuição
defensável precisa estar na combinação, e deve ser testada contra as ferramentas acima:

1. **Resultado com nota fiscal**: contrato comum (fonte, método, incerteza, supressão,
   versão) e manifesto de execução reproduzível, aplicado a qualquer domínio.
2. **Confiabilidade da localização**: auditar a qualidade geográfica do cadastro (coordenada
   individual, CEP, divergência com o CNEFE) e propagar essa incerteza ao indicador, sem
   inventar coordenadas.
3. **Privacidade fail-closed** por padrão em indicadores territoriais.
4. **Uso por município pequeno**: fluxo de ponta a ponta com dados públicos e processamento local.

Cada item acima é hipótese a ser comparada com a literatura antes de ser reivindicada.

## Fontes consultadas

- OECD, Data Spaces (oecd.org/en/publications/data-spaces-between-co-ordination-challenges-financial-viability-and-public-policy_0066f11b-en)
- UN-GGIM, GSGF (ggim.un.org; un.org/globalgeospatial)
- github.com/ipea/accessibility; zenodo.org/records/20443535 (UrbanIneq)
- scielo.br/j/csc/a/TSLPZqBwMjKkPMBcnCYCwRB (GeoCNES)
- scielo.br/j/csc/a/nJmZ95qnLMk6PWFThFVYXrx (mapa de equipes de atenção primária)
- journal.r-project.org/articles/RJ-2023-039 (emdi)
