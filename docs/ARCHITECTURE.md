# Arquitetura inicial

## Estilo

Monólito modular Python, com execução local e processamento em lote. A separação em módulos deve refletir responsabilidades de domínio, não infraestrutura distribuída.

## Camadas previstas

- **Contratos:** definições estáveis de território, fonte, indicador e execução.
- **Ingestão:** adaptadores para arquivos e fontes públicas.
- **Normalização:** dimensões territoriais e demográficas.
- **Ciência:** métodos estatísticos e demográficos.
- **Qualidade:** regras de validação e cobertura.
- **Proveniência:** hashes, versões, parâmetros e linhagem.
- **Armazenamento:** arquivos analíticos e catálogo local.
- **Pipeline:** coordenação de uma execução completa.
- **CLI:** interface operacional para pesquisadores e analistas.

## Fluxo alvo

Fonte pública → staging → normalização → validação → método científico → indicador e incerteza → proveniência → exportação.

## Decisões deliberadas

- Dados brutos e resultados locais não entram no Git.
- O núcleo científico não depende da interface de usuário.
- Nenhum resultado será chamado de causal sem desenho causal apropriado.
- Alocação descritiva por causa não será apresentada como decomposição clássica de Arriaga por causa.
- A integração com bibliotecas científicas existentes ocorrerá por adaptadores testados; fórmulas validadas não serão copiadas sem necessidade.

## Relação com outros projetos

- **mosaico-sus** é uma dependência de mão única: o Mosaico Territorial pode usá-lo para os cálculos de mortalidade e sobrevivência, mas o mosaico-sus não depende deste projeto e não deve passar a depender, para continuar enxuto e independente.
- O contrato `Resultado` é deliberadamente neutro quanto ao domínio. Isso permite que outras aplicações, como estudos de abastecimento alimentar municipal, registrem seus indicadores no mesmo formato, sem acoplamento de código.
- Resultados `inferido` nunca devem ser apresentados como `observado`.

## Estado

Este documento descreve a arquitetura pretendida para a primeira fase. Estão implementados: leitura de CSV e Parquet, validação de código municipal, manifesto de arquivo, manifesto de execução e os contratos de território, fonte, indicador, resultado e execução. Cálculo de indicadores, incerteza, normalização demográfica, armazenamento e pipeline completo ainda precisam ser implementados e validados.
