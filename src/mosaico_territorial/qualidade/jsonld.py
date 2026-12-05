"""Exporta o Certificado Territorial em JSON-LD com vocabulários abertos do W3C.

Qualidade em DQV (que estende DCAT) e proveniência em PROV-O, para que qualquer sistema
leia o laudo sem conhecer o esquema próprio. A exportação não acrescenta informação: tudo
o que sai está no certificado.
"""

from __future__ import annotations

from typing import Any

from mosaico_territorial.contratos.certificado import CertificadoTerritorial

NS_MT = "https://github.com/vladimirsejas/mosaico-territorial/ns#"

CONTEXTO: dict[str, str] = {
    "dqv": "http://www.w3.org/ns/dqv#",
    "prov": "http://www.w3.org/ns/prov#",
    "dcterms": "http://purl.org/dc/terms/",
    "xsd": "http://www.w3.org/2001/XMLSchema#",
    "mt": NS_MT,
}


def _medida(
    id_base: str, metrica: str, valor: float | int | str, unidade: str | None = None
) -> dict:
    medida: dict[str, Any] = {
        "@id": f"{id_base}/medida/{metrica}",
        "@type": "dqv:QualityMeasurement",
        "dqv:computedOn": {"@id": id_base},
        "dqv:isMeasurementOf": {"@id": f"mt:metrica/{metrica}"},
        "dqv:value": valor,
    }
    if unidade:
        medida["mt:unidade"] = unidade
    return medida


def certificado_para_jsonld(cert: CertificadoTerritorial) -> dict[str, Any]:
    """Converte o certificado em um documento JSON-LD (grafo com DQV e PROV-O)."""
    base = f"urn:mosaico:resultado:{cert.identificador_cientifico()}"
    atividade = f"{base}/emissao"
    prov = cert.proveniencia

    medidas = [
        _medida(base, "semiIntervalo95", cert.incerteza.semi_intervalo, cert.unidade),
        _medida(base, "incertezaPadrao", cert.incerteza.incerteza_padrao, cert.unidade),
        _medida(base, "totalObitos", cert.completude.total_obitos),
        _medida(base, "faixasSemObitos", cert.completude.faixas_sem_obitos),
        _medida(base, "celulasAbaixoLimiar", cert.privacidade.celulas_abaixo_limiar),
        _medida(base, "riscoReidentificacao", cert.privacidade.risco),
        _medida(base, "adequacaoParaDecisao", cert.adequacao),
    ]
    if cert.estabilidade.status == "avaliada" and cert.estabilidade.indice is not None:
        medidas.append(_medida(base, "estabilidadeTerritorial", cert.estabilidade.indice))
    for fonte, parcela in cert.incerteza.contribuicoes.items():
        medidas.append(_medida(base, f"contribuicaoVariancia/{fonte}", parcela))

    entradas = [
        {
            "@id": f"urn:sha256:{h}",
            "@type": "prov:Entity",
            "dcterms:title": nome,
            "dcterms:identifier": h,
        }
        for nome, h in prov.entradas_sha256.items()
    ]
    return {
        "@context": CONTEXTO,
        "@graph": [
            {
                "@id": base,
                "@type": ["prov:Entity", "mt:IndicadorTerritorial"],
                "dcterms:identifier": cert.identificador_cientifico(),
                "mt:indicador": cert.indicador_id,
                "mt:territorio": cert.territorio_codigo,
                "mt:periodo": cert.periodo,
                "mt:sexo": cert.sexo,
                "mt:valor": cert.valor,
                "mt:unidade": cert.unidade,
                "mt:estabilidadeStatus": cert.estabilidade.status,
                "dqv:hasQualityMeasurement": [{"@id": m["@id"]} for m in medidas],
                "prov:wasGeneratedBy": {"@id": atividade},
                "prov:wasDerivedFrom": [{"@id": e["@id"]} for e in entradas],
            },
            {
                "@id": atividade,
                "@type": "prov:Activity",
                "dcterms:description": prov.reexecucao,
                "mt:versaoMetodo": prov.versao_metodo,
                "mt:malhaTerritorial": prov.malha_territorial,
                "mt:commit": prov.commit_git,
                "prov:used": [{"@id": e["@id"]} for e in entradas],
            },
            *entradas,
            *medidas,
        ],
    }
