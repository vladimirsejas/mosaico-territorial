# Experimento Mosaico 001: o laudo em cinco regiões e a sensibilidade ao recorte

Dois resultados preliminares, ambos reproduzíveis com os scripts do repositório. Nenhum deles
é resultado final de artigo.

## Parte A: o laudo em cinco regiões do Brasil

Fonte: emissão nacional de e0 (esperança de vida ao nascer, 2022–2024) para 558 microrregiões
e dois sexos, a partir dos dados públicos do EXPVIDA. Script: `scripts/experimento_001.py`.
Uma região por grande região do país (um estado de cada).

| Região | Laudos | Semi-intervalo mediano (anos) | A | B | C | D | Estabilidade avaliada | Maior município muda e0 em mais de 1 ano |
|---|---|---|---|---|---|---|---|---|
| Sudeste (SP) | 126 | 0,49 | 58 | 51 | 17 | 0 | 93,7% | 11,1% |
| Nordeste (BA) | 64 | 0,61 | 14 | 39 | 9 | 2 | 100% | 20,3% |
| Norte (PA) | 44 | 0,72 | 3 | 18 | 15 | 8 | 90,9% | 45,5% |
| Sul (RS) | 70 | 0,60 | 17 | 35 | 17 | 1 | 90,0% | 17,1% |
| Centro-Oeste (GO) | 36 | 0,82 | 9 | 13 | 12 | 2 | 80,6% | 13,9% |

Leitura: o laudo distingue as regiões de um modo que o número sozinho não mostra. No Pará,
quase metade dos laudos tem um município cuja retirada muda a esperança de vida da microrregião
em mais de um ano, e 8 de 44 laudos recebem nota D. No Sudeste nenhum recebe D. A diferença
vem de microrregiões com poucos municípios, um deles dominante, e de populações menores.

Ressalva importante: as medianas de e0 de algumas regiões do Norte e Nordeste saíram altas
(por exemplo, 78,7 no Pará, com os dois sexos misturados). Isso é coerente com subregistro de
óbitos, que infla a esperança de vida e que o laudo declara como fonte de incerteza **não
quantificada**. Por isso a nota A–D hoje mede a precisão estatística e a estabilidade, não a
exatidão. Quantificar o subregistro é um passo planejado.

## Parte B: sensibilidade ao recorte (MAUP) em mundo sintético

Script: `scripts/maup_sintetico.py`. Um mundo com risco que varia no espaço (gradiente e dois
focos), 30 partições aleatórias para cada número de zonas, 150 pontos de teste fixos. Para cada
ponto compara-se a dispersão da taxa da zona que o contém entre partições (efeito do recorte)
com a dispersão esperada só pelo acaso de Poisson, que é o que o intervalo do laudo mede.

| Zonas | Dispersão entre recortes | Dispersão pelo acaso | Razão |
|---|---|---|---|
| 10 | 0,0037 | 0,0022 | 1,64 |
| 25 | 0,0042 | 0,0035 | 1,20 |
| 50 | 0,0050 | 0,0048 | 1,04 |
| 100 | 0,0063 | 0,0066 | 1,01 |
| 200 | 0,0077 | 0,0088 | 0,93 |
| 400 | 0,0109 | 0,0118 | 1,02 |

Leitura: com recortes grossos (10 a 25 zonas) a escolha do recorte move o indicador mais do
que o acaso, e o intervalo de confiança comum não vê isso. Com recortes finos a diferença some.
Isto sustenta a hipótese de que o laudo precisa de uma medida de estabilidade territorial
separada da incerteza estatística. O mundo é sintético e simples; falta repetir com recortes
reais (por exemplo, municípios agregados de formas alternativas) quando houver óbitos por
idade por município.

## Limites

Apenas uma fonte de dados (EXPVIDA), um período, um indicador. Nota A–D é regra provisória sem
estudo com usuários. Reexecução verificada em uma máquina só.

## Parte C: quanto o subregistro de óbitos pesaria (cenário, não estimativa)

Script: `scripts/sensibilidade_subregistro.py`. Os óbitos de todas as idades são multiplicados
por 1/(1−s), com s = 5%, 10% e 20%. É um cenário uniforme e explícito; o subregistro real varia
com idade e lugar e ainda não foi estimado.

| Estado | Queda mediana de e0 com 5% | Laudos em que a queda supera o semi-intervalo (5%) | Queda mediana com 10% |
|---|---|---|---|
| SP | 0,72 ano | 82,5% | 1,46 |
| BA | 0,85 ano | 84,4% | 1,73 |
| PA | 0,84 ano | 61,4% | 1,71 |
| RS | 0,73 ano | 72,9% | 1,49 |
| GO | 0,80 ano | 50,0% | 1,64 |

Leitura: se faltassem apenas 5% dos óbitos registrados, a esperança de vida cairia cerca de
0,7 a 0,85 ano ao corrigir, tanto quanto o próprio intervalo de confiança do laudo (mediana
0,5 a 0,8 ano). Ou seja, a fonte de incerteza que o laudo hoje só declara como não quantificada
tem o mesmo tamanho da que ele quantifica. Isso justifica incluí-la no laudo como cenário de
sensibilidade, e não apenas como aviso. O teste deste experimento não diz qual cenário é o
real.
