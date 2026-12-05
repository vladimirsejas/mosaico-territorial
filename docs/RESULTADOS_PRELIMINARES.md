# Resultados preliminares: estabilidade territorial da expectativa de vida

Dados: e0 de microrregiões e municípios do EXPVIDA (SIM/POPSVS), seis períodos, 2000–2024.
Estes resultados são exploratórios e a regra de nota é provisória.

## O que se confirmou e o que não

A margem de erro (Poisson) e a influência de um município sobre a unidade são medidas
diferentes, com correlação positiva e fraca (Spearman de 0,16 a 0,39 conforme o período).

A instabilidade por influência, porém, é quase toda **dominância**: entre resultados de margem
de erro estreita (até 0,5 ano), retirar um município muda o valor da microrregião em mais de
1 ano em 3,3% dos casos quando o maior município tem menos de 30% da população, em 10,9%
entre 30% e 50%, e em 42,3% quando tem 50% ou mais (1.587 resultados, seis períodos).
Com limite de 0,5 ano, 25,7%, 41,5% e 68,6%, respectivamente.

Leitura honesta: onde nenhum município domina, a média da unidade é estável mesmo havendo
heterogeneidade real entre os municípios (I² mediano de 0,76). Onde um município domina, o
número da microrregião é, na prática, o número desse município. O certificado deve dizer
isso, e não rotular a unidade de "instável".

## Limites

- Proxy de sensibilidade à agregação, não teste de MAUP com malhas alternativas (faltam
  óbitos por idade por município).
- O limite de 1 ano na nota é arbitrário; a sensibilidade em scripts/sensibilidade_estabilidade.py
  mostra que a conclusão qualitativa se mantém para limites de 0,5 a 2 anos.
- Os cortes de 30% e 50% de dominância são descritivos, não validados.

Reprodução: scripts/separar_dominancia.py e scripts/sensibilidade_estabilidade.py.

## Harmonização contra verdade sintética e contra o tobler

`scripts/benchmark_sintetico.py` cria um mundo de 20 mil indivíduos em 20 km por 20 km, com
núcleos urbanos, agrega em 30 zonas-fonte e transfere para 60 zonas-alvo diferentes, onde a
contagem verdadeira é conhecida. Foram 30 réplicas para cada nível de concentração urbana.
Erro mediano (WAPE, soma dos erros absolutos sobre o total):

| Concentração | Areal (nosso) | tobler | Dasimétrico | Pop. auxiliar |
|---|---|---|---|---|
| 0% (uniforme) | 0,035 | 0,035 | 0,034 | 0,059 |
| 50% | 0,355 | 0,355 | 0,325 | 0,052 |
| 80% | 0,540 | 0,540 | 0,449 | 0,046 |

O peso areal do mosaico-territorial dá o mesmo resultado do `area_interpolate` do tobler
(teste automático). Quando a população é concentrada, o peso areal erra de 35% a 54% e o
peso por população auxiliar (amostra de 30% dos pontos, deslocados cerca de 150 m) erra
cerca de 5%. Com população uniforme o areal é melhor, porque o auxiliar tem ruído de
amostragem. A máscara dasimétrica deste teste é simples (150 m de buffer em torno da
amostra) e ajuda pouco; uma máscara real (uso do solo) deve ir melhor, o que ainda não foi
testado. O mundo é sintético: o resultado mostra o comportamento dos métodos, não o erro
em dados reais.
