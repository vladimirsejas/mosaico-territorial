# Códigos territoriais

O código oficial de município do IBGE possui sete dígitos e deve ser tratado como texto. O projeto não deve converter identificadores territoriais para números inteiros.

A função `normalizar_codigo_ibge_municipio` remove espaços externos e valida apenas presença, conteúdo numérico e comprimento. Ela **não** valida o dígito verificador, não resolve códigos antigos e não transforma códigos de outros sistemas (por exemplo, códigos internos de arquivos administrativos) em códigos IBGE.

Essas conversões exigem tabelas de correspondência versionadas, fonte identificada e testes específicos. Não completar zeros ou inferir correspondências silenciosamente.
