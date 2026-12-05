# Visão: Mosaico Territorial

**Mosaico Territorial: plataforma de inteligência e análise de políticas públicas.**

O Mosaico Territorial não é uma cópia do mosaico-sus com outro nome. Os dois compartilham a
mesma ambição de rigor, mas têm identidades, públicos e escopos diferentes.

## Relação com o mosaico-sus

- **mosaico-sus** é a base científica preservada: uma biblioteca especializada que transforma
  dados públicos do SUS em indicadores territoriais, associada à publicação no JOSS. Mantém
  seu código, sua identidade e sua finalidade. Não é alterado por este projeto e não depende
  dele.
- **Mosaico Territorial** é a evolução do conceito: um motor de inteligência territorial para
  políticas públicas. Usa o mosaico-sus como uma de suas ferramentas científicas (o motor de
  mortalidade e sobrevivência) e acrescenta o que a biblioteca não pretende ser: integração
  de domínios, procedência, catálogo versionado e apoio à decisão.

## O que ele não é

Não é um painel de mapas e gráficos, não é um segundo mosaico-sus e não se limita à saúde.
Mortalidade e expectativa de vida são o **primeiro domínio científico**, escolhido para
construir uma base sólida; a arquitetura nasce preparada para receber outros.

## Perguntas que ele deve saber responder

1. Onde estão as maiores desigualdades?
2. Quais territórios apresentam maior vulnerabilidade?
3. Onde os serviços públicos são insuficientes em relação à população?
4. Como os indicadores mudam ao longo do tempo?
5. Onde uma política pública deveria concentrar atenção?

Cada resposta traz o valor, a incerteza, a fonte e a receita para refazer o cálculo.

## Dimensões (domínios)

Saúde e mortalidade; expectativa de vida e sobrevivência; educação; vulnerabilidade social;
infraestrutura e serviços públicos; desigualdades territoriais; distribuição e acesso às
políticas públicas. Entram progressivamente, um por vez, sempre no mesmo contrato.

## O que precisa nascer de novo

Não outro mosaico-sus, e sim uma arquitetura capaz de:

1. integrar motores especializados e independentes (saúde via mosaico-sus; outros domínios
   com motores próprios);
2. preservar a procedência dos dados (contrato `Resultado` e manifesto de execução, já
   implementados);
3. produzir indicadores comparáveis entre domínios e reproduzíveis por terceiros;
4. publicar um catálogo versionado e citável, com atlas e API construídos sobre ele;
5. apoiar decisão com honestidade estatística: intervalos de incerteza e limites do dado.

## Diferencial

Estatística pública com "nota fiscal": quem recebe um resultado verifica a fonte, repete o
cálculo e vê quanto confiar, em qualquer domínio.

## Para quem

Secretarias municipais e estaduais, consórcios intermunicipais, órgãos de controle,
pesquisadores e jornalistas de dados. Núcleo aberto e serviço de implantação de observatórios.

## Caminho técnico

- **Fase 1, domínio fundador (saúde).** Cálculo validado contra o EXPVIDA (São Paulo e
  microrregião de Rio Claro, feito); leitura de óbitos e população brutos; Rio Claro como
  piloto municipal.
- **Fase 2, segundo domínio.** Abastecimento alimentar (AGRONEXO) no mesmo contrato, provando
  que a arquitetura não é só de saúde.
- **Fase 3, comparabilidade e catálogo.** Indicadores de domínios distintos lado a lado,
  versionamento e primeiro atlas.
- **Fase 4, escala.** Brasil inteiro, novos domínios e piloto com uma prefeitura.

## Princípios

Nenhum resultado sem fonte e método. Observado, estimado e inferido nunca se misturam. Dados
pessoais não entram. O mosaico-sus permanece intacto e independente.
