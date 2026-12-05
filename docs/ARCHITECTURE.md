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
- Os motores analíticos são próprios do projeto e validados contra resultados publicados; bibliotecas externas podem entrar apenas como adaptadores opcionais, nunca no núcleo.

## Relação com outros projetos

- **mosaico-sus** é um projeto independente e uma referência técnica para a validação do EXPVIDA. O Mosaico Territorial não depende dele: o motor de sobrevivência (`motores/sobrevivencia.py`) é próprio, implementado a partir do método demográfico clássico, e os testes comparam seus resultados com os valores publicados pelo EXPVIDA.
- O contrato `Resultado` é deliberadamente neutro quanto ao domínio. Isso permite que outras aplicações, como estudos de abastecimento alimentar municipal, registrem seus indicadores no mesmo formato, sem acoplamento de código.
- Resultados `inferido` nunca devem ser apresentados como `observado`.

## Estado

Este documento descreve a arquitetura pretendida para a primeira fase. Estão implementados: leitura de CSV e Parquet, validação de código municipal, manifesto de arquivo, manifesto de execução e os contratos de território, fonte, indicador, resultado e execução. Cálculo de indicadores, incerteza, normalização demográfica, armazenamento e pipeline completo ainda precisam ser implementados e validados.
