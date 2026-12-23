import json

import pytest

from app.dados import ErroDados, carregar


def _escrever(tmp_path, conteudo):
    caminho = tmp_path / "criaturas.json"
    caminho.write_text(json.dumps(conteudo), encoding="utf-8")
    return caminho


def _entrada(**alteracoes):
    base = {"id": 1, "nome": "Teste", "tipos": ["Normal"], "altura_m": 1.0, "peso_kg": 2.0, "ficha": "Texto."}
    base.update(alteracoes)
    return base


def test_os_dados_de_exemplo_carregam_ordenados():
    criaturas = carregar()
    assert len(criaturas) >= 5
    assert [c.id for c in criaturas] == sorted(c.id for c in criaturas)
    assert criaturas[0].numero == "001"
    assert all(c.ficha and c.tipos for c in criaturas)


def test_pronuncia_e_categoria_sao_opcionais(tmp_path):
    criatura = carregar(_escrever(tmp_path, [_entrada()]))[0]
    assert criatura.pronuncia == "Teste"
    assert criatura.categoria == ""


def test_ids_repetidos_sao_recusados(tmp_path):
    with pytest.raises(ErroDados, match="mais de uma vez"):
        carregar(_escrever(tmp_path, [_entrada(), _entrada()]))


def test_campo_em_falta_diz_qual(tmp_path):
    entrada = _entrada()
    del entrada["peso_kg"]
    with pytest.raises(ErroDados, match="peso_kg"):
        carregar(_escrever(tmp_path, [entrada]))


def test_ficheiro_inexistente_e_json_invalido(tmp_path):
    with pytest.raises(ErroDados, match="não encontrei"):
        carregar(tmp_path / "nada.json")
    mau = tmp_path / "mau.json"
    mau.write_text("{", encoding="utf-8")
    with pytest.raises(ErroDados, match="JSON"):
        carregar(mau)
