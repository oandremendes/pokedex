"""Raspberry Pi: ecrã ST7789 por SPI, botões e LED por GPIO.

Ainda não foi testado em hardware: confirma a rotação do ecrã (config.ECRA_ROTACAO)
e os pinos quando montares o protótipo.

Dependências só do Pi:  pip install st7789 gpiozero pillow
"""
from __future__ import annotations

import os
from collections import deque

# O pygame só compõe a imagem em memória; quem a mostra é o ecrã SPI.
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame  # noqa: E402

from .. import config  # noqa: E402
from ..eventos import Botao  # noqa: E402


class PlataformaPi:
    def __init__(self):
        self._fila: deque[Botao] = deque()
        self._botoes = []
        self._ecra = None
        self._led = None

    def iniciar(self) -> None:
        import st7789
        from gpiozero import LED, Button

        pygame.display.init()
        pygame.display.set_mode((1, 1))

        self._ecra = st7789.ST7789(
            port=config.ECRA_PORTA_SPI,
            cs=config.ECRA_CS,
            dc=config.ECRA_DC,
            rst=config.ECRA_RST,
            backlight=config.ECRA_BL,
            width=config.LARGURA,
            height=config.ALTURA,
            rotation=config.ECRA_ROTACAO,
            spi_speed_hz=40_000_000,
        )
        self._ecra.begin()

        for nome, pino in config.PINOS_BOTOES.items():
            botao = Button(pino, pull_up=True, bounce_time=0.02, hold_time=0.35, hold_repeat=True)
            logico = Botao[nome]
            botao.when_pressed = lambda logico=logico: self._fila.append(logico)
            if logico in (Botao.CIMA, Botao.BAIXO):  # só o cima/baixo repete ao manter premido
                botao.hold_repeat = True
                botao.when_held = lambda logico=logico: self._fila.append(logico)
            self._botoes.append(botao)

        self._led = LED(config.PINO_LED)

    def ler_botoes(self) -> list[Botao]:
        pygame.event.pump()
        botoes = []
        while self._fila:
            botoes.append(self._fila.popleft())
        return botoes

    def led(self, aceso: bool) -> None:
        if self._led is not None:
            self._led.value = 1 if aceso else 0

    def apresentar(self, quadro: pygame.Surface) -> None:
        from PIL import Image

        pixeis = pygame.image.tobytes(quadro, "RGB")
        self._ecra.display(Image.frombytes("RGB", quadro.get_size(), pixeis))

    def fechar(self) -> None:
        if self._led is not None:
            self._led.off()
        if self._ecra is not None:
            self._ecra.set_backlight(0)
        pygame.display.quit()
