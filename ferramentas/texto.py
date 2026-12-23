"""Prepara o texto que vai ser dito: frase completa, com números e unidades por extenso."""
from __future__ import annotations

import re

from num2words import num2words

from app.dados import Criatura

# unidade -> (singular, plural)
UNIDADES = {
    "kg": ("quilo", "quilos"),
    "km": ("quilómetro", "quilómetros"),
    "cm": ("centímetro", "centímetros"),
    "m": ("metro", "metros"),
    "g": ("grama", "gramas"),
}
_NUMERO = r"\d+(?:[.,]\d+)?"
_COM_UNIDADE = re.compile(rf"({_NUMERO})\s*({'|'.join(UNIDADES)})\b")
_SOLTO = re.compile(_NUMERO)


def por_extenso(numero: str | float) -> str:
    """'0,7' -> 'zero vírgula sete'; '6,0' -> 'seis'; 25 -> 'vinte e cinco'."""
    valor = float(str(numero).replace(",", "."))
    if valor == int(valor):
        return num2words(int(valor), lang="pt")
    return num2words(valor, lang="pt")


def _com_unidade(encontro: re.Match) -> str:
    numero, unidade = encontro.group(1), encontro.group(2)
    singular, plural = UNIDADES[unidade]
    valor = float(numero.replace(",", "."))
    return f"{por_extenso(numero)} {singular if valor == 1 else plural}"


def normalizar(texto: str) -> str:
    """Escreve por extenso tudo o que um modelo de voz costuma ler mal."""
    texto = _COM_UNIDADE.sub(_com_unidade, texto)
    texto = _SOLTO.sub(lambda e: por_extenso(e.group(0)), texto)
    return re.sub(r"\s+", " ", texto).strip()


def frase(criatura: Criatura, modelo: str, modelo_sem_categoria: str | None = None) -> str:
    """Monta a frase a dizer a partir do modelo definido em voz.toml.

    Campos disponíveis: {nome} (usa a pronúncia), {categoria}, {tipos}, {altura},
    {peso}, {numero} e {ficha}.
    """
    if not criatura.categoria and modelo_sem_categoria:
        modelo = modelo_sem_categoria
    campos = {
        "nome": criatura.pronuncia or criatura.nome,
        "categoria": criatura.categoria,
        "tipos": " e ".join(criatura.tipos),
        "altura": f"{str(criatura.altura_m).replace('.', ',')} m",
        "peso": f"{str(criatura.peso_kg).replace('.', ',')} kg",
        "numero": str(criatura.id),
        "ficha": criatura.ficha,
    }
    return normalizar(modelo.format(**campos))
