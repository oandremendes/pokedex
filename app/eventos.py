"""Botões lógicos, iguais no PC (teclado) e no Pi (GPIO)."""
from enum import Enum, auto


class Botao(Enum):
    CIMA = auto()
    BAIXO = auto()
    ESQUERDA = auto()
    DIREITA = auto()
    A = auto()
    B = auto()
    X = auto()
    Y = auto()  # reservado para a fase 2 (identificar)
    SAIR = auto()  # só existe no PC: fecha a janela
