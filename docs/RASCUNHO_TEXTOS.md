# Rascunhos de texto (versão 0, para revisão)

Rascunhos de partida, nenhum pronto para envio. Autoria e decisões finais são do autor do
projeto.

## Resumo para artigo de software (JOSS)

Mosaico Territorial é uma biblioteca Python de código aberto para produzir indicadores
territoriais comparáveis entre mapas, períodos e fontes de dados diferentes. Ela oferece
normalização de códigos e períodos, harmonização espacial (areal, por população auxiliar e
dasimétrica) com verificação de conservação, e motores de indicadores com incerteza. Cada
valor sai acompanhado de um Certificado Territorial, que registra incerteza, estabilidade
territorial, completude, risco de privacidade e proveniência reexecutável, e pode ser exportado
em formatos abertos (W3C DQV e PROV-O). A biblioteca é validada contra resultados publicados e
contra a biblioteca tobler, e inclui testes com verdade sintética.

## Resumo para artigo de método (o Certificado)

Indicadores territoriais costumam circular como um número, sem informar quanto ele muda se o
recorte territorial mudar, quão precisa é a estimativa, quão completa é a fonte ou se a
publicação expõe pessoas. Propomos um laudo padronizado, emitido junto com cada indicador, que
reúne essas dimensões e uma nota de adequação para decisão. Demonstramos o laudo na esperança
de vida de 558 microrregiões brasileiras. Em simulação, mostramos que com recortes grossos a
escolha do recorte altera o indicador mais do que o acaso amostral, o que o intervalo de
confiança usual não captura. O laudo torna visíveis instabilidades que o número sozinho esconde.

## Resumo para Inova/FAPESP (infraestrutura)

O projeto constrói uma infraestrutura científica aberta para comparar indicadores entre
territórios brasileiros com rastreabilidade. O problema: gestores e pesquisadores comparam
números calculados sobre recortes, períodos e fontes diferentes sem saber o quanto a
comparação é confiável. A solução: um motor de harmonização e um laudo (Certificado
Territorial) anexado a cada indicador. Estágio atual: núcleo implementado e testado, com 1.116
laudos emitidos para o Brasil inteiro e reexecução verificada. Próximos passos: validação em
três ou mais regiões, estudo com usuários da regra de adequação, quantificação do subregistro
de óbitos e publicação do software e do método.
