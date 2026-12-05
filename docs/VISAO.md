# Visão: Mosaico Territorial

**Mosaico Territorial: infraestrutura de inteligência territorial para políticas públicas.**

O Mosaico Territorial é um projeto independente. Tem a mesma estatura de ambição do
mosaico-sus, mas outra natureza: identidade, arquitetura e fundamentos científicos próprios.
Não é um mosaico-sus maior, nem um agregador de bibliotecas, nem um painel de mapas.

## Natureza do projeto

O mosaico-sus parte de uma fonte (o SUS) e produz indicadores de saúde. O Mosaico Territorial
parte de um problema que atravessa qualquer fonte pública: os dados chegam em unidades
territoriais diferentes (município, microrregião, setor censitário, CEP, área de cobertura de
um serviço), essas unidades mudam com o tempo, e os números só se comparam se esse problema
for resolvido com rigor. O território é o objeto científico do projeto.

O mosaico-sus é uma referência técnica e não determina a arquitetura. O código do
Mosaico Territorial não depende dele.

## Motores analíticos próprios

1. **Sobrevivência** (implementado): tábua de vida abreviada com incerteza por simulação,
   validada contra os valores publicados pelo EXPVIDA (São Paulo e microrregião de Rio Claro).
2. **Harmonização territorial**: tradução de dados entre unidades territoriais, no espaço e
   no tempo, com a incerteza da tradução.
3. **Estimação em áreas pequenas**: números confiáveis onde a amostra é pequena.
4. **Desigualdade e concentração**: medidas entre territórios.
5. **Acesso a serviços**: relação entre oferta de serviço e população atendida.

Todos produzem o mesmo contrato `Resultado` e o mesmo manifesto de execução, que são a
espinha dorsal de confiança do projeto (fonte, método, natureza observado/estimado/inferido,
incerteza e receita para refazer o cálculo).

## Perguntas que o sistema responde

Onde estão as maiores desigualdades? Quais territórios são mais vulneráveis? Onde os serviços
públicos são insuficientes para a população? Como os indicadores mudam no tempo? Onde uma
política pública deveria concentrar atenção?

## Domínios

Saúde e mortalidade (primeiro domínio, escolhido para construir base sólida); alimentação e
abastecimento (AGRONEXO); educação; vulnerabilidade social; infraestrutura e serviços;
acesso a políticas públicas. Entram um de cada vez, no mesmo contrato.

## Fundamentos

Quatro modelos sustentam o projeto: o modelo territorial (unidades, hierarquias e
correspondências), o modelo de evidências (fonte, observação, estimativa, incerteza),
o modelo de relações (cruzar domínios sem confundir associação com causa) e o modelo de
reprodutibilidade (refazer qualquer resultado a partir de dados, método, parâmetros e
versões). O inventário do que já existe está em `docs/MATRIZ_REAPROVEITAMENTO.md`.

## Relação com outros projetos

- **Ciranda**: infraestrutura federada para descobrir e compartilhar catálogos e evidências
  públicas. O Ciranda faz circular o conhecimento; o Mosaico Territorial o investiga. São
  projetos independentes e complementares, sem dependência obrigatória entre si.
- **mosaico-sus**: ferramenta científica externa de saúde, preservada, que pode ser usada como
  referência ou adaptador opcional.
- **MISM, MISM2 e MISM3**: fontes de experiência e método territorial, com identidades e
  históricos próprios; não são alterados.

## Para quem

Secretarias municipais e estaduais, consórcios intermunicipais, órgãos de controle,
pesquisadores e jornalistas de dados.

## Caminho até fevereiro de 2027

- **Dezembro**: motor de sobrevivência próprio validado (feito); dados brutos de óbitos e
  população de Rio Claro; e0 municipal com incerteza.
- **Janeiro**: segundo domínio (alimentação, com dados do AGRONEXO) no mesmo contrato e
  primeiro motor de harmonização territorial.
- **Fevereiro**: catálogo simples de indicadores e demonstração de Rio Claro, com número,
  incerteza e fonte, pronta para edital (Inova, FAPESP ou similar).

## Princípios

Nenhum resultado sem fonte e método. Observado, estimado e inferido nunca se misturam. Dados
pessoais não entram. Motores próprios, validados contra resultados publicados.
