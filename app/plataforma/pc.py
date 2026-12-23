"""PC: o ecrã de 320×240 é ampliado numa janela e o teclado faz de botões.

Setas = direcional · Enter ou Z = A · Backspace ou X = B · S = X · D = Y · Esc = sair
"""
from __future__ import annotations

import pygame

from .. import config
from ..eventos import Botao

TECLAS = {
    pygame.K_UP: Botao.CIMA,
    pygame.K_DOWN: Botao.BAIXO,
    pygame.K_LEFT: Botao.ESQUERDA,
    pygame.K_RIGHT: Botao.DIREITA,
    pygame.K_RETURN: Botao.A,
    pygame.K_z: Botao.A,
    pygame.K_BACKSPACE: Botao.B,
    pygame.K_x: Botao.B,
    pygame.K_s: Botao.X,
    pygame.K_d: Botao.Y,
    pygame.K_ESCAPE: Botao.SAIR,
}


class PlataformaPC:
    def __init__(self, escala: int = 3):
        self.escala = escala
        self.janela: pygame.Surface | None = None
        self._led = False

    def iniciar(self) -> None:
        pygame.display.init()
        tamanho = (config.LARGURA * self.escala, config.ALTURA * self.escala)
        self.janela = pygame.display.set_mode(tamanho)
        pygame.display.set_caption("Dex de Bolso")
        pygame.key.set_repeat(350, 90)  # manter a tecla premida repete, como no aparelho

    def ler_botoes(self) -> list[Botao]:
        botoes = []
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                botoes.append(Botao.SAIR)
            elif evento.type == pygame.KEYDOWN and evento.key in TECLAS:
                botoes.append(TECLAS[evento.key])
        return botoes

    def led(self, aceso: bool) -> None:
        self._led = aceso

    def apresentar(self, quadro: pygame.Surface) -> None:
        pygame.transform.scale(quadro, self.janela.get_size(), self.janela)
        if self._led:  # o LED de voz aparece como um ponto no canto da janela
            pygame.draw.circle(self.janela, config.VOZ, (self.janela.get_width() - 14, self.janela.get_height() - 14), 8)
        pygame.display.flip()

    def fechar(self) -> None:
        pygame.display.quit()
