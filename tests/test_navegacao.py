from app.dados import Criatura
from app.ecras.ficha import LINHAS_POR_PAGINA, Ficha
from app.ecras.lista import LINHAS_VISIVEIS, Lista
from app.eventos import Botao
from app.main import Aplicacao


class SomFalso:
    """Regista o que seria tocado, sem placa de som."""

    def __init__(self):
        self.volume = 0.8
        self.tocadas = []
        self.paragens = 0
        self._ocupado = False

    def tocar(self, criatura):
        self.tocadas.append(criatura.id)
        self._ocupado = True
        return True

    def parar(self):
        self.paragens += 1
        self._ocupado = False

    def a_tocar(self):
        return self._ocupado

    def mudar_volume(self, passo):
        self.volume = round(max(0.0, min(1.0, self.volume + passo)), 2)
        return self.volume


def criaturas(n, ficha="Texto curto."):
    return [Criatura(i, f"Bicho {i}", f"Bicho {i}", ("Normal",), 1.0, 2.0, ficha) for i in range(1, n + 1)]


def test_lista_da_a_volta_nos_extremos():
    lista = Lista(criaturas(30))
    lista.tratar(Botao.CIMA)
    assert lista.selecionado == 29
    lista.tratar(Botao.BAIXO)
    assert lista.selecionado == 0


def test_lista_salta_dez_e_para_nos_limites():
    lista = Lista(criaturas(25))
    lista.tratar(Botao.DIREITA)
    assert lista.selecionado == 10
    lista.tratar(Botao.DIREITA)
    lista.tratar(Botao.DIREITA)
    assert lista.selecionado == 24
    lista.tratar(Botao.ESQUERDA)
    lista.tratar(Botao.ESQUERDA)
    lista.tratar(Botao.ESQUERDA)
    assert lista.selecionado == 0


def test_a_linha_selecionada_fica_sempre_visivel():
    lista = Lista(criaturas(151))
    for botao in [Botao.BAIXO] * 40 + [Botao.DIREITA] * 5 + [Botao.CIMA] * 70 + [Botao.ESQUERDA] * 3:
        lista.tratar(botao)
        assert lista.primeira <= lista.selecionado < lista.primeira + LINHAS_VISIVEIS


def test_ficha_pagina_o_texto_longo():
    longo = " ".join(["palavra"] * 120)
    ficha = Ficha(criaturas(3, longo), 0)
    assert len(ficha._paginas) > 1
    assert all(len(p) <= LINHAS_POR_PAGINA for p in ficha._paginas)
    ficha.tratar(Botao.ESQUERDA)
    assert ficha.pagina == 0
    for _ in range(50):
        ficha.tratar(Botao.DIREITA)
    assert ficha.pagina == len(ficha._paginas) - 1
    ficha.tratar(Botao.BAIXO)  # mudar de criatura volta à primeira página
    assert ficha.pagina == 0 and ficha.indice == 1


def test_percurso_completo_lista_ficha_lista():
    som = SomFalso()
    app = Aplicacao(criaturas(12), som)
    app.tratar(Botao.BAIXO)
    app.tratar(Botao.A)                 # abre a ficha 2 e recita
    assert app.ficha is not None and som.tocadas == [2]
    app.tratar(Botao.A)                 # repete
    app.tratar(Botao.BAIXO)             # passa à ficha 3 e recita
    assert som.tocadas == [2, 2, 3]
    app.desenhar()
    app.tratar(Botao.B)                 # volta à lista, na criatura onde estava
    assert app.ficha is None and som.paragens == 1
    assert app.lista.selecionado == 2
    app.desenhar()


def test_volume_sobe_e_recomeca(tmp_path):
    som = SomFalso()
    app = Aplicacao(criaturas(3), som)
    app.tratar(Botao.X)
    app.tratar(Botao.X)
    assert som.volume == 1.0
    app.tratar(Botao.X)
    assert som.volume == 0.0


def test_sair_termina_o_ciclo():
    app = Aplicacao(criaturas(3), SomFalso())
    app.tratar(Botao.SAIR)
    assert app.a_correr is False
