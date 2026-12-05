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

## Estado

Este documento descreve a arquitetura pretendida para a primeira fase. Os módulos de ingestão, cálculo, incerteza, armazenamento e proveniência ainda precisam ser implementados e validados.
