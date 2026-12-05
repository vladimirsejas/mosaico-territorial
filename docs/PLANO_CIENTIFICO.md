# Plano científico do Mosaico Territorial

Objetivo: infraestrutura aberta e auditável de **comparabilidade territorial**: levar dados
de divisões geográficas diferentes (setor, CEP, bairro, município, microrregião, área de
serviço) para uma base comum, dizendo sempre quanta confiança o resultado merece.
Rio Claro é só caso de desenvolvimento e teste; a demonstração é nacional.

## Escopo (superconjunto do plano sugerido pelo ChatGPT)

1. Base territorial: geometrias, códigos (IBGE 6/7 dígitos, dígito verificador), períodos,
   hierarquia, validação espacial, CRS métrico. **Feito (Etapa 1).**
2. Harmonização: areal, por população (pontos CNEFE), dasimétrica (máscara habitável),
   conservação de totais verificada, tipos extensivo e intensivo. **Areal e população feitos;
   dasimétrica na sequência.**
3. Incerteza e sensibilidade: divergência entre métodos, Monte Carlo de localização,
   qualidade da geocodificação propagada ao resultado.
4. MAUP: o mesmo indicador em escalas e zoneamentos alternativos, com medida de
   instabilidade.
5. Validação e benchmark: verdade conhecida sintética, comparação com `tobler`, com
   referências publicadas e com o EXPVIDA (7032/7032 já validados).
6. Mortalidade e sobrevivência: motor próprio de tábua de vida (feito); primeiro produto
   nacional: e0 de 558 microrregiões como `Resultado` com manifesto.
7. Pequenas áreas: suavização e estimação para municípios com poucos óbitos.
8. Desigualdade: Theil, Gini, concentração, decomposição entre/dentro de territórios.
9. Acesso a serviços: tempo/distância a CNES e equipamentos, com incerteza de localização.
10. Privacidade fail-closed: supressão por regra, nunca por omissão silenciosa.
11. Proveniência: contrato `Resultado` + manifesto (SHA-256, versões, commit).
12. Interoperabilidade: mapeamento para OGC API Features, STAC, DCAT, SDMX, GSGF 2.0
    (compatibilidade conceitual, sem alegar certificação) e princípios FAIR.
13. Armazenamento: Parquet + DuckDB, catálogo versionado e citável.
14. Experimento Mosaico 001 e dois artigos; preparo para submissão JOSS.

## Cronograma até fevereiro de 2027

- Dezembro/2026: dasimétrica, incerteza e sensibilidade, benchmark sintético, e0 nacional
  como `Resultado`.
- Janeiro/2027: MAUP, benchmark contra `tobler`, desigualdade, Experimento 001 (dados reais
  de pelo menos três regiões do país), Parquet/DuckDB e catálogo.
- Fevereiro/2027: documentação, mapeamento de padrões, texto para Inova/FAPESP, rascunho
  do artigo. Acesso a serviços e pequenas áreas entram se os anteriores estiverem
  validados; nada é declarado validado sem teste.

## Regras

Nada é afirmado como novo sem a matriz de anterioridade (docs/ANTERIORIDADE.md). Toda
transformação de dados deve conservar totais ou dizer por que não conserva.
