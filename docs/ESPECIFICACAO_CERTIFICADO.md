# Certificado Territorial: especificação (versão 0.1, rascunho)

O Certificado Territorial é o laudo que acompanha obrigatoriamente um valor de indicador
em um território e período. O valor diz *quanto*; o certificado diz *quanto confiar*,
*por quê* e *como refazer*. Esquema legível por máquina: `certificado_esquema.json`.
Exemplo real completo: `certificado_exemplo.json`.

## Princípios

1. Obrigatório: nenhum valor é publicado sem o seu certificado.
2. Honestidade sobre o que falta: componente não avaliado é declarado `nao_avaliada`;
   ausência de avaliação nunca vale como boa qualidade.
3. Fechado por padrão: sem informação suficiente sobre a fonte, o risco é tratado como
   restrito, e contagens pequenas não aparecem no laudo.
4. Reexecutável: o laudo traz o necessário para refazer o cálculo e comparar o resultado.
5. Convenções são declaradas como convenções: limiares e regras de nota são registrados no
   próprio laudo, com a ressalva de que não são garantias formais.

## Campos

**Identificação.** `versao_esquema`, `indicador_id`, `territorio_codigo`, `periodo`
(intervalo de datas ISO), `sexo`, `valor`, `unidade`.

**incerteza.** `incerteza_padrao` (equivalente a um desvio padrão), `semi_intervalo`
(metade da largura do intervalo), `nivel_confianca` (0,95), `metodo` (simulação de Poisson
dos óbitos, no espírito do suplemento 1 do GUM), `contribuicoes` (parcela da variância
atribuída a cada fonte quantificada; hoje, a aleatoriedade dos óbitos por faixa etária,
somando 1) e `fontes_nao_quantificadas` (o que existe e ainda não foi medido: subnotificação,
erro de população, erro de idade).

**estabilidade.** `status` (`avaliada` ou `nao_avaliada`), `indice` (de 0 a 1),
`metodo`, `metricas` e `nota`. O índice é 1 menos o excesso de heterogeneidade de Cochran
(I²) entre as subunidades da unidade; as métricas incluem a maior parcela de população de
uma subunidade e o deslocamento máximo do valor ao retirar uma subunidade. A `nota` aponta
a subunidade mais influente. É um indicador de sensibilidade à agregação, não um teste
completo do problema da unidade de área modificável.

**completude.** `total_obitos`, `faixas_sem_obitos`, `faixas_total`, `menor_celula_publicada`
e `menor_celula_suprimida`. A menor contagem só aparece se for pelo menos 10; abaixo disso o
campo fica vazio e `menor_celula_suprimida` é verdadeiro.

**privacidade.** `risco` (`baixo`, `medio`, `alto`, `nao_avaliado`), `regra`, `limiar_celula`
(10, convenção das estatísticas vitais dos EUA), `fonte_publica` e `celulas_abaixo_limiar`.
Em fonte pública o risco adicional é baixo; em fonte restrita, 1 a 3 células pequenas dão
risco médio e 4 ou mais, alto. Não é garantia formal de privacidade.

**proveniencia.** `entradas_sha256` (hash de cada arquivo de entrada), `commit_git`,
`versao_metodo`, `malha_territorial`, `reexecucao` (comando) e `ambiente` (versões das
bibliotecas e do Python).

**Nota de adequação.** `adequacao` (A a D), `adequacao_regra` e `componentes_avaliados`.
Regra v0.3, provisória: semi-intervalo de até 0,5 ano é A, até 1,0 é B, até 2,0 é C, acima
disso é D; faixa etária sem pessoas-ano é D; se a estabilidade foi avaliada e retirar uma
subunidade muda o valor em mais de 1 ano, a nota cai um nível.

## Identificadores

`identificador()` é o SHA-256 do laudo completo. `identificador_cientifico()` é o SHA-256
do laudo sem commit, comando e ambiente: dois laudos com o mesmo identificador científico
dizem a mesma coisa sobre o indicador, mesmo emitidos em máquinas ou commits diferentes.
`scripts/verificar_reexecucao.py` compara lotes por esse identificador.

## Codificação em padrões abertos

Implementado: `qualidade/jsonld.py` (`certificado_para_jsonld`) exporta o laudo como JSON-LD,
com as medidas em W3C DQV (que estende DCAT) e a proveniência em W3C PROV-O. O objetivo é
que qualquer sistema leia o laudo sem conhecer este esquema. Os 1.116 laudos da emissão
nacional foram lidos por rdflib e consultados com SPARQL (por exemplo, os 66 resultados com
nota D). Planejado: facetas de linhagem em OpenLineage.

## O que já foi verificado e o que não

Verificado: emissão de 1.116 certificados (558 microrregiões, dois sexos, 2022–2024),
valores iguais aos publicados pelo EXPVIDA, reexecução em clone limpo com versões diferentes
de numpy e pandas com o mesmo conteúdo científico nos 1.116 laudos.

Não verificado: reexecução em outra máquina ou sistema operacional; validade da nota de
adequação para decisão (regra provisória, sem estudo com usuários); teste de estabilidade
com malhas alternativas (faltam óbitos por idade por município); fontes de incerteza além
da aleatoriedade dos óbitos; codificação em OpenLineage.

## Anterioridade

Veja `ANTERIORIDADE.md`: as peças (proveniência, incerteza, MAUP, privacidade, rótulos de
qualidade) existem em comunidades separadas; a hipótese é que o laudo unificado, emitido
junto com cada indicador territorial, é a contribuição.
