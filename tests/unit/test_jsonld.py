import json

import pytest

from mosaico_territorial.qualidade.jsonld import certificado_para_jsonld
from tests.unit.test_certificado import emitir, obitos

rdflib = pytest.importorskip("rdflib")

DQV = "http://www.w3.org/ns/dqv#"
PROV = "http://www.w3.org/ns/prov#"


def grafo(cert):
    g = rdflib.Graph()
    g.parse(data=json.dumps(certificado_para_jsonld(cert)), format="json-ld")
    return g


def test_jsonld_e_valido_e_tem_medidas_dqv_e_proveniencia():
    g = grafo(emitir(obitos()))
    medidas = list(g.subjects(rdflib.RDF.type, rdflib.URIRef(DQV + "QualityMeasurement")))
    assert len(medidas) >= 7
    consulta = f"""
        SELECT ?m WHERE {{
          ?r <{DQV}hasQualityMeasurement> ?m .
          ?m <{DQV}computedOn> ?r .
          ?r <{PROV}wasGeneratedBy> ?a .
          ?a <{PROV}used> ?e .
        }}"""
    assert len(list(g.query(consulta))) == len(medidas)


def test_contribuicoes_viram_medidas_e_estabilidade_so_se_avaliada():
    cert = emitir(obitos())
    nomes = {m["@id"].rsplit("/medida/", 1)[1] for m in certificado_para_jsonld(cert)["@graph"]
             if "/medida/" in str(m.get("@id"))}
    assert "semiIntervalo95" in nomes
    assert "estabilidadeTerritorial" not in nomes  # nao avaliada neste certificado
    assert any(n.startswith("contribuicaoVariancia/") for n in nomes)


def test_nenhum_valor_a_mais_que_o_certificado():
    cert = emitir(obitos())
    texto = json.dumps(certificado_para_jsonld(cert), ensure_ascii=False)
    assert cert.identificador_cientifico() in texto
    assert str(cert.proveniencia.entradas_sha256["x.csv"]) in texto
