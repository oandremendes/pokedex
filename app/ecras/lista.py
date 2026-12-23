"""Ecrã da lista: número e nome de cada criatura, com a linha selecionada em destaque."""
from __future__ import annotations

import pygame

from .. import config, ui
from ..dados import Criatura
from ..eventos import Botao

ALTURA_CABECALHO = 30
ALTURA_LINHA = 26
LINHAS_VISIVEIS = (config.ALTURA - ALTURA_CABECALHO) // ALTURA_LINHA
SALTO = 10


class Lista:
    def __init__(self, criaturas: list[Criatura], selecionado: int = 0):
        self.criaturas = criaturas
        self.selecionado = selecionado
        self.primeira = 0
        self._ajustar_janela()

    def tratar(self, botao: Botao) -> str | None:
        """Devolve 'abrir' quando o utilizador escolhe a linha selecionada."""
        total = len(self.criaturas)
        if botao is Botao.CIMA:
            self.selecionado = (self.selecionado - 1) % total
        elif botao is Botao.BAIXO:
            self.selecionado = (self.selecionado + 1) % total
        elif botao is Botao.ESQUERDA:
            self.selecionado = max(0, self.selecionado - SALTO)
        elif botao is Botao.DIREITA:
            self.selecionado = min(total - 1, self.selecionado + SALTO)
        elif botao is Botao.A:
            return "abrir"
        self._ajustar_janela()
        return None

    def _ajustar_janela(self) -> None:
        if self.selecionado < self.primeira:
            self.primeira = self.selecionado
        elif self.selecionado >= self.primeira + LINHAS_VISIVEIS:
            self.primeira = self.selecionado - LINHAS_VISIVEIS + 1

    def desenhar(self, s: pygame.Surface, volume: float) -> None:
        s.fill(config.FUNDO)
        pygame.draw.rect(s, config.PAINEL, (0, 0, config.LARGURA, ALTURA_CABECALHO))
        ui.texto(s, "DEX DE BOLSO", (10, ALTURA_CABECALHO // 2), 18, config.ACENTO, True, "midleft")
        contador = f"{self.selecionado + 1} de {len(self.criaturas)}"
        ui.texto(s, contador, (config.LARGURA - 10, ALTURA_CABECALHO // 2), 12, config.TEXTO_FRACO, ancora="midright")

        self._volume(s, volume)

        visiveis = self.criaturas[self.primeira:self.primeira + LINHAS_VISIVEIS]
        for i, criatura in enumerate(visiveis):
            y = ALTURA_CABECALHO + i * ALTURA_LINHA
            meio = y + ALTURA_LINHA // 2
            escolhida = self.primeira + i == self.selecionado
            if escolhida:
                pygame.draw.rect(s, config.PAINEL, (0, y, config.LARGURA - 6, ALTURA_LINHA))
                pygame.draw.rect(s, config.ACENTO, (0, y, 4, ALTURA_LINHA))
            ui.texto(s, f"Nº {criatura.numero}", (14, meio), 12, config.TEXTO_FRACO, ancora="midleft")
            cor = config.ACENTO if escolhida else config.TEXTO
            ui.texto(s, criatura.nome, (72, meio), 15, cor, ancora="midleft")
            x = config.LARGURA - 22
            for tipo in reversed(criatura.tipos):
                pygame.draw.circle(s, ui.cor_do_tipo(tipo), (x, meio), 5)
                x -= 14

        self._barra_de_posicao(s)

    def _volume(self, s: pygame.Surface, volume: float) -> None:
        """Cinco barras crescentes; as acesas mostram o volume atual."""
        acesas = round(volume * 5)
        base = ALTURA_CABECALHO // 2 + 6
        for i in range(5):
            altura = 4 + i * 2
            cor = config.TEXTO_FRACO if i < acesas else config.LINHA
            pygame.draw.rect(s, cor, (config.LARGURA - 100 + i * 5, base - altura, 3, altura))

    def _barra_de_posicao(self, s: pygame.Surface) -> None:
        total = len(self.criaturas)
        if total <= LINHAS_VISIVEIS:
            return
        calha = pygame.Rect(config.LARGURA - 4, ALTURA_CABECALHO + 2, 3, config.ALTURA - ALTURA_CABECALHO - 4)
        pygame.draw.rect(s, config.LINHA, calha, border_radius=2)
        altura = max(12, calha.height * LINHAS_VISIVEIS // total)
        percurso = calha.height - altura
        y = calha.y + percurso * self.primeira // (total - LINHAS_VISIVEIS)
        pygame.draw.rect(s, config.ACENTO, (calha.x, y, 3, altura), border_radius=2)
