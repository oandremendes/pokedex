"""Leitura e validação de dados/criaturas.json."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from . import config


class ErroDados(ValueError):
    """O ficheiro de dados existe mas tem um problema que impede o arranque."""


@dataclass(frozen=True)
class Criatura:
    id: int
    nome: str
    pronuncia: str
    tipos: tuple[str, ...]
    altura_m: float
    peso_kg: float
    ficha: str
    categoria: str = ""  # opcional: "Semente", "Lagarto"...

    @property
    def numero(self) -> str:
        return f"{self.id:03d}"

    @property
    def caminho_imagem(self) -> Path:
        return config.PASTA_IMAGENS / f"{self.numero}.png"

    @property
    def caminho_audio(self) -> Path:
        return config.PASTA_AUDIO / f"{self.numero}.ogg"


_CAMPOS = ("id", "nome", "tipos", "altura_m", "peso_kg", "ficha")


def _criar(entrada: dict, posicao: int) -> Criatura:
    em_falta = [c for c in _CAMPOS if c not in entrada]
    if em_falta:
        raise ErroDados(f"entrada {posicao}: faltam os campos {', '.join(em_falta)}")
    try:
        ident = int(entrada["id"])
        altura = float(entrada["altura_m"])
        peso = float(entrada["peso_kg"])
    except (TypeError, ValueError) as erro:
        raise ErroDados(f"entrada {posicao}: id, altura_m e peso_kg têm de ser números") from erro
    if ident < 1:
        raise ErroDados(f"entrada {posicao}: o id tem de ser 1 ou mais")
    nome = str(entrada["nome"]).strip()
    if not nome:
        raise ErroDados(f"entrada {posicao}: o nome está vazio")
    tipos = entrada["tipos"]
    if not isinstance(tipos, list) or not tipos:
        raise ErroDados(f"entrada {posicao} ({nome}): tipos tem de ser uma lista com pelo menos um tipo")
    return Criatura(
        id=ident,
        nome=nome,
        pronuncia=str(entrada.get("pronuncia") or nome).strip(),
        tipos=tuple(str(t) for t in tipos),
        altura_m=altura,
        peso_kg=peso,
        ficha=str(entrada["ficha"]).strip(),
        categoria=str(entrada.get("categoria") or "").strip(),
    )


def carregar(caminho: Path | None = None) -> list[Criatura]:
    """Devolve as criaturas ordenadas por número."""
    caminho = Path(caminho) if caminho else config.FICHEIRO_CRIATURAS
    try:
        bruto = json.loads(caminho.read_text(encoding="utf-8"))
    except FileNotFoundError as erro:
        raise ErroDados(f"não encontrei {caminho}") from erro
    except json.JSONDecodeError as erro:
        raise ErroDados(f"{caminho.name} não é JSON válido: {erro}") from erro
    if not isinstance(bruto, list) or not bruto:
        raise ErroDados(f"{caminho.name} tem de ser uma lista com pelo menos uma entrada")

    criaturas = [_criar(entrada, i + 1) for i, entrada in enumerate(bruto)]
    vistos: set[int] = set()
    for criatura in criaturas:
        if criatura.id in vistos:
            raise ErroDados(f"o id {criatura.id} aparece mais de uma vez")
        vistos.add(criatura.id)
    return sorted(criaturas, key=lambda c: c.id)
