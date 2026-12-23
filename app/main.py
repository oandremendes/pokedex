"""Ciclo principal: lê botões, troca de ecrãs, desenha e comanda a voz.

Correr no PC:   python -m app.main
Correr no Pi:   igual; a plataforma é detetada sozinha (ou DEX_PLATAFORMA=pi).
"""
from __future__ import annotations

import sys

import pygame

from . import config, plataforma as plataformas
from .dados import ErroDados, carregar
from .ecras.ficha import Ficha
from .ecras.lista import Lista
from .eventos import Botao
from .som import Som

PASSO_VOLUME = 0.1


class Aplicacao:
    """Estado da aplicação, separado da plataforma para se poder testar sem ecrã."""

    def __init__(self, criaturas, som: Som):
        self.criaturas = criaturas
        self.som = som
        self.quadro = pygame.Surface((config.LARGURA, config.ALTURA))
        self.lista = Lista(criaturas)
        self.ficha: Ficha | None = None
        self.a_correr = True
        self.tempo_s = 0.0

    def tratar(self, botao: Botao) -> None:
        if botao is Botao.SAIR:
            self.a_correr = False
        elif self.ficha is None:
            self._tratar_lista(botao)
        else:
            self._tratar_ficha(botao)

    def _tratar_lista(self, botao: Botao) -> None:
        if botao is Botao.X:
            self.som.mudar_volume(PASSO_VOLUME if self.som.volume < 1.0 else -1.0)
            return
        if self.lista.tratar(botao) == "abrir":
            self.ficha = Ficha(self.criaturas, self.lista.selecionado)
            self.som.tocar(self.ficha.criatura)

    def _tratar_ficha(self, botao: Botao) -> None:
        resultado = self.ficha.tratar(botao)
        if resultado == "voltar":
            self.som.parar()
            self.lista.selecionado = self.ficha.indice
            self.lista._ajustar_janela()
            self.ficha = None
        elif resultado in ("repetir", "mudou"):
            self.som.tocar(self.ficha.criatura)

    def a_falar(self) -> bool:
        return self.som.a_tocar()

    def desenhar(self) -> pygame.Surface:
        if self.ficha is None:
            self.lista.desenhar(self.quadro, self.som.volume)
        else:
            self.ficha.desenhar(self.quadro, self.a_falar(), self.tempo_s)
        return self.quadro


def correr() -> int:
    try:
        criaturas = carregar()
    except ErroDados as erro:
        print(f"Erro nos dados: {erro}", file=sys.stderr)
        return 1

    plat = plataformas.criar()
    plat.iniciar()
    pygame.font.init()
    som = Som()
    aplicacao = Aplicacao(criaturas, som)
    relogio = pygame.time.Clock()
    try:
        while aplicacao.a_correr:
            for botao in plat.ler_botoes():
                aplicacao.tratar(botao)
            plat.led(aplicacao.a_falar())
            plat.apresentar(aplicacao.desenhar())
            aplicacao.tempo_s += relogio.tick(config.FPS) / 1000
    except KeyboardInterrupt:
        pass
    finally:
        som.fechar()
        plat.fechar()
    return 0


if __name__ == "__main__":
    raise SystemExit(correr())
