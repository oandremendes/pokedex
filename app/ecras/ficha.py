"""Ecrã da ficha: imagem, número, nome, tipos, medidas e texto de uma criatura."""
from __future__ import annotations

import math

import pygame

from .. import config, ui
from ..dados import Criatura
from ..eventos import Botao

ALTURA_BARRA = 28
CAIXA_IMAGEM = pygame.Rect(10, 36, 96, 96)
TEXTO_X, TEXTO_Y = 10, 142
TEXTO_LARGURA = config.LARGURA - 20
ALTURA_LINHA_TEXTO = 17
LINHAS_POR_PAGINA = 5
TAMANHO_TEXTO = 13


class Ficha:
    def __init__(self, criaturas: list[Criatura], indice: int):
        self.criaturas = criaturas
        self.indice = indice
        self.pagina = 0
        self._imagens: dict[int, pygame.Surface | None] = {}
        self._paginas: list[list[str]] = []
        self._preparar()

    @property
    def criatura(self) -> Criatura:
        return self.criaturas[self.indice]

    def _preparar(self) -> None:
        linhas = ui.quebrar_texto(self.criatura.ficha, ui.fonte(TAMANHO_TEXTO), TEXTO_LARGURA)
        self._paginas = [
            linhas[i:i + LINHAS_POR_PAGINA] for i in range(0, len(linhas), LINHAS_POR_PAGINA)
        ] or [[]]
        self.pagina = 0

    def tratar(self, botao: Botao) -> str | None:
        """Devolve 'voltar', 'repetir' ou 'mudou' (passou para outra criatura)."""
        total = len(self.criaturas)
        if botao is Botao.B:
            return "voltar"
        if botao is Botao.A:
            return "repetir"
        if botao in (Botao.CIMA, Botao.BAIXO):
            passo = -1 if botao is Botao.CIMA else 1
            self.indice = (self.indice + passo) % total
            self._preparar()
            return "mudou"
        if botao is Botao.ESQUERDA:
            self.pagina = max(0, self.pagina - 1)
        elif botao is Botao.DIREITA:
            self.pagina = min(len(self._paginas) - 1, self.pagina + 1)
        return None

    def _imagem(self) -> pygame.Surface | None:
        criatura = self.criatura
        if criatura.id not in self._imagens:
            imagem = None
            if criatura.caminho_imagem.exists():
                try:
                    original = pygame.image.load(str(criatura.caminho_imagem)).convert_alpha()
                    escala = min(CAIXA_IMAGEM.width / original.get_width(),
                                 CAIXA_IMAGEM.height / original.get_height())
                    tamanho = (max(1, round(original.get_width() * escala)),
                               max(1, round(original.get_height() * escala)))
                    imagem = pygame.transform.smoothscale(original, tamanho)
                except pygame.error:
                    imagem = None
            self._imagens[criatura.id] = imagem
        return self._imagens[criatura.id]

    def desenhar(self, s: pygame.Surface, a_falar: bool, tempo_s: float) -> None:
        criatura = self.criatura
        s.fill(config.FUNDO)

        # Barra de cima: número, posição e indicador de voz.
        pygame.draw.rect(s, config.PAINEL, (0, 0, config.LARGURA, ALTURA_BARRA))
        ui.texto(s, f"Nº {criatura.numero}", (10, ALTURA_BARRA // 2), 16, config.ACENTO, True, "midleft")
        posicao = f"{self.indice + 1} de {len(self.criaturas)}"
        ui.texto(s, posicao, (config.LARGURA - 30, ALTURA_BARRA // 2), 12, config.TEXTO_FRACO, ancora="midright")
        centro = (config.LARGURA - 14, ALTURA_BARRA // 2)
        if a_falar:
            raio = 4 + round(2 * (1 + math.sin(tempo_s * 9)))
            pygame.draw.circle(s, config.VOZ, centro, raio)
        else:
            pygame.draw.circle(s, config.LINHA, centro, 4)

        # Imagem, ou um cartão com o número quando ainda não há ficheiro.
        pygame.draw.rect(s, config.PAINEL, CAIXA_IMAGEM, border_radius=8)
        imagem = self._imagem()
        if imagem:
            s.blit(imagem, imagem.get_rect(center=CAIXA_IMAGEM.center))
        else:
            ui.texto(s, criatura.numero, CAIXA_IMAGEM.center, 34, config.LINHA, True, "center")
            ui.texto(s, "sem imagem", (CAIXA_IMAGEM.centerx, CAIXA_IMAGEM.bottom - 12), 10,
                     config.TEXTO_FRACO, ancora="center")

        # Nome, tipos e medidas.
        x = CAIXA_IMAGEM.right + 12
        ui.texto(s, criatura.nome, (x, 36), 24, config.TEXTO, True)
        if criatura.categoria:
            ui.texto(s, f"Pokémon {criatura.categoria}", (x, 58), 11, config.TEXTO_FRACO)
        fim = x
        for tipo in criatura.tipos:
            fim = ui.etiqueta(s, tipo, ui.cor_do_tipo(tipo), fim, 76) + 6
        ui.texto(s, "Altura", (x, 100), 10, config.TEXTO_FRACO)
        ui.texto(s, f"{ui.decimal(criatura.altura_m)} m", (x, 112), 15, config.TEXTO)
        ui.texto(s, "Peso", (x + 96, 100), 10, config.TEXTO_FRACO)
        ui.texto(s, f"{ui.decimal(criatura.peso_kg)} kg", (x + 96, 112), 15, config.TEXTO)

        # Texto da ficha, paginado.
        pygame.draw.line(s, config.LINHA, (10, 136), (config.LARGURA - 10, 136))
        for i, linha in enumerate(self._paginas[self.pagina]):
            ui.texto(s, linha, (TEXTO_X, TEXTO_Y + i * ALTURA_LINHA_TEXTO), TAMANHO_TEXTO, config.TEXTO)
        if len(self._paginas) > 1:
            largura = 10 * len(self._paginas) - 4
            x0 = (config.LARGURA - largura) // 2
            for i in range(len(self._paginas)):
                cor = config.ACENTO if i == self.pagina else config.LINHA
                pygame.draw.circle(s, cor, (x0 + 3 + i * 10, config.ALTURA - 7), 3)
