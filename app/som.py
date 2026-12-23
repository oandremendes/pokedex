"""Reprodução dos ficheiros de voz. Sem placa de som, fica em silêncio sem falhar."""
from __future__ import annotations

import pygame

from .dados import Criatura


class Som:
    def __init__(self, volume: float = 0.8):
        self.volume = max(0.0, min(1.0, volume))
        try:
            pygame.mixer.init()
            pygame.mixer.music.set_volume(self.volume)
            self.ativo = True
        except pygame.error:
            self.ativo = False

    def tocar(self, criatura: Criatura) -> bool:
        """Toca a ficha em voz. Devolve False se não houver ficheiro ou som."""
        if not self.ativo:
            return False
        caminho = criatura.caminho_audio
        if not caminho.exists():
            self.parar()
            return False
        try:
            pygame.mixer.music.load(str(caminho))
            pygame.mixer.music.play()
        except pygame.error:
            return False
        return True

    def parar(self) -> None:
        if self.ativo:
            pygame.mixer.music.stop()

    def a_tocar(self) -> bool:
        return self.ativo and pygame.mixer.music.get_busy()

    def mudar_volume(self, passo: float) -> float:
        self.volume = round(max(0.0, min(1.0, self.volume + passo)), 2)
        if self.ativo:
            pygame.mixer.music.set_volume(self.volume)
        return self.volume

    def fechar(self) -> None:
        if self.ativo:
            pygame.mixer.quit()
            self.ativo = False
