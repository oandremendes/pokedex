"""Pequenos utilitários de desenho partilhados pelos ecrãs."""
from __future__ import annotations

from functools import lru_cache

import pygame

from . import config


@lru_cache(maxsize=None)
def fonte(tamanho: int, negrito: bool = False) -> pygame.font.Font:
    """Tipo de letra do sistema se existir, senão o que vem com o pygame."""
    if negrito:
        return pygame.font.Font(None, tamanho)  # o tipo incluído no pygame já é negrito
    caminho = pygame.font.match_font("dejavusans") or pygame.font.match_font("freesans")
    return pygame.font.Font(caminho, tamanho)


def texto(superficie, conteudo, pos, tamanho=14, cor=config.TEXTO, negrito=False, ancora="topleft"):
    imagem = fonte(tamanho, negrito).render(conteudo, True, cor)
    caixa = imagem.get_rect(**{ancora: pos})
    superficie.blit(imagem, caixa)
    return caixa


def quebrar_texto(conteudo: str, tipo: pygame.font.Font, largura: int) -> list[str]:
    """Parte o texto em linhas que cabem na largura dada, sem cortar palavras."""
    linhas: list[str] = []
    atual = ""
    for palavra in conteudo.split():
        tentativa = f"{atual} {palavra}".strip()
        if tipo.size(tentativa)[0] <= largura or not atual:
            atual = tentativa
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def decimal(valor: float) -> str:
    """0.7 -> '0,7' (vírgula decimal, como se escreve em Portugal)."""
    return f"{valor:.1f}".replace(".", ",")


def cor_do_tipo(tipo: str) -> tuple[int, int, int]:
    return config.CORES_TIPO.get(tipo, config.COR_TIPO_DESCONHECIDO)


def etiqueta(superficie, conteudo: str, cor, x: int, y: int) -> int:
    """Desenha uma etiqueta arredondada e devolve o x onde ela acaba."""
    tipo = fonte(14, negrito=True)
    largura = tipo.size(conteudo)[0] + 14
    caixa = pygame.Rect(x, y, largura, 17)
    pygame.draw.rect(superficie, cor, caixa, border_radius=8)
    imagem = tipo.render(conteudo, True, config.SOBRE_ACENTO)
    superficie.blit(imagem, imagem.get_rect(center=caixa.center))
    return caixa.right
