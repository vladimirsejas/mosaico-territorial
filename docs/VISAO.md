# Visão: o Mosaico Territorial como plataforma

O mosaico-sus calcula indicadores de saúde com rigor. O Mosaico Territorial é maior: é a
plataforma que permite a qualquer pessoa perguntar sobre **qualquer política pública, em
qualquer município do Brasil**, e receber de volta o número, a incerteza, a origem dos dados
e a receita exata para refazer o cálculo. Estatística pública com "nota fiscal".

## O problema

Os dados oficiais existem, mas estão espalhados em dezenas de fontes (DATASUS, IBGE, INEP,
CNES, CONAB, FNDE, INMET e outras), em formatos e códigos diferentes. Cada prefeitura, cada
pesquisador e cada jornalista refaz a mesma limpeza, chega a números ligeiramente diferentes e
não consegue provar de onde vieram. Há 5.570 municípios, e a maioria não tem equipe técnica
para isso.

## O que o sistema é

1. **Espinha dorsal de confiança.** Contrato comum de resultado (território, período, método,
   natureza observado/estimado/inferido, incerteza, supressão) e manifesto de execução com hash,
   parâmetros, versões e commit. Já implementado e validado.
2. **Adaptadores de fontes públicas.** Um registro de fontes em que cada adaptador baixa, lê e
   normaliza uma base oficial para o mesmo modelo territorial, sem copiar fórmulas.
3. **Motores de cálculo plugáveis.** Saúde usa o mosaico-sus, que continua independente.
   Outros domínios entram como motores próprios: abastecimento alimentar e merenda escolar
   (AGRONEXO), educação, assistência social, clima.
4. **Catálogo de indicadores versionado e citável.** Cada indicador publicado tem identificador,
   versão do método e resultados reproduzíveis; uma mudança de fonte ou de método gera nova
   versão, e a diferença entre versões é explicável.
5. **Atlas municipal e API.** Painéis e uma API aberta que consomem o catálogo, nunca o
   contrário. Primeiro o motor, depois a vitrine.
6. **Apoio à decisão com honestidade estatística.** Toda recomendação mostra o intervalo de
   incerteza e o que o dado não sabe.

## O que o torna diferente

Plataformas de indicadores mostram números. Esta entrega números **que se auditam sozinhos**:
quem recebe um resultado consegue verificar a fonte, repetir o cálculo e ver quanto confiar.
Esse é o núcleo de inovação: reprodutibilidade e incerteza como padrão, em escala nacional.

## Para quem

Secretarias municipais e estaduais de saúde, educação e assistência; consórcios
intermunicipais; órgãos de controle; pesquisadores e jornalistas de dados. Modelo possível:
núcleo aberto (MIT) e serviço de implantação de observatórios municipais.

## Caminho técnico (entregas verificáveis)

- **Fase 1, motor de saúde confiável.** Cálculo validado contra o EXPVIDA (feito para São Paulo
  e para a microrregião de Rio Claro); leitura do SIM e da população brutos; município de
  Rio Claro como piloto; 27 UFs.
- **Fase 2, segundo domínio.** Abastecimento alimentar municipal (AGRONEXO) no mesmo contrato,
  provando que a plataforma não é só de saúde.
- **Fase 3, catálogo e API.** Publicação versionada dos indicadores, comparação entre versões e
  primeiro atlas municipal.
- **Fase 4, escala.** Brasil inteiro (5.570 municípios), novos domínios e piloto com uma
  prefeitura real.

## Evidência que já existe

Contrato de resultado e manifesto de execução; integração com o mosaico-sus; 61 testes e CI
verde; 12 estimativas da microrregião de Rio Claro e a de São Paulo reproduzindo o EXPVIDA;
dados públicos de Rio Claro já coletados no AGRONEXO como segundo domínio.

## Princípios inegociáveis

Não há resultado sem fonte e método. Observado, estimado e inferido nunca se misturam.
Dados pessoais não entram. O mosaico-sus não depende deste projeto.
