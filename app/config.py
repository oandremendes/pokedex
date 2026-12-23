"""Constantes partilhadas: dimensões, cores, pinos e caminhos."""
from pathlib import Path

# Ecrã lógico. No PC é ampliado numa janela; no Pi é enviado tal e qual por SPI.
LARGURA, ALTURA = 320, 240
FPS = 30

RAIZ = Path(__file__).resolve().parent.parent
PASTA_DADOS = RAIZ / "dados"
FICHEIRO_CRIATURAS = PASTA_DADOS / "criaturas.json"
PASTA_IMAGENS = PASTA_DADOS / "imagens"
PASTA_AUDIO = PASTA_DADOS / "audio"

# Paleta própria do projeto.
FUNDO = (14, 20, 32)
PAINEL = (26, 35, 54)
LINHA = (46, 60, 88)
TEXTO = (233, 239, 248)
TEXTO_FRACO = (140, 156, 184)
ACENTO = (255, 178, 48)
SOBRE_ACENTO = (30, 22, 6)
VOZ = (70, 214, 200)

# Uma cor por tipo, para os marcadores da lista e as etiquetas da ficha.
CORES_TIPO = {
    "Normal": (168, 168, 150),
    "Fogo": (240, 120, 60),
    "Água": (80, 150, 240),
    "Planta": (110, 200, 90),
    "Elétrico": (245, 205, 60),
    "Gelo": (140, 215, 220),
    "Lutador": (200, 80, 70),
    "Veneno": (170, 90, 190),
    "Terra": (215, 180, 100),
    "Voador": (150, 160, 240),
    "Psíquico": (245, 100, 150),
    "Inseto": (165, 185, 50),
    "Pedra": (180, 160, 90),
    "Fantasma": (115, 95, 165),
    "Dragão": (110, 90, 240),
    "Sombrio": (110, 90, 80),
    "Aço": (160, 170, 190),
    "Fada": (240, 160, 200),
}
COR_TIPO_DESCONHECIDO = (120, 130, 150)

# Pinos em numeração BCM, iguais aos do plano de hardware.
PINOS_BOTOES = {
    "CIMA": 5,
    "BAIXO": 6,
    "ESQUERDA": 16,
    "DIREITA": 26,
    "A": 17,
    "B": 22,
    "X": 23,
    "Y": 24,
}
PINO_LED = 12
ECRA_PORTA_SPI = 0
ECRA_CS = 0
ECRA_DC = 25
ECRA_RST = 27
ECRA_BL = 13
ECRA_ROTACAO = 0  # 0, 90, 180 ou 270; acerta-se com o ecrã na mão
