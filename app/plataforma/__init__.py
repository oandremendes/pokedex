"""Escolhe a camada de hardware: janela e teclado no PC, SPI e GPIO no Pi."""
from __future__ import annotations

import os
from pathlib import Path


def _e_raspberry_pi() -> bool:
    modelo = Path("/proc/device-tree/model")
    try:
        return "Raspberry Pi" in modelo.read_text(errors="ignore")
    except OSError:
        return False


def criar(nome: str | None = None):
    nome = nome or os.environ.get("DEX_PLATAFORMA") or ("pi" if _e_raspberry_pi() else "pc")
    if nome == "pi":
        from .pi import PlataformaPi
        return PlataformaPi()
    if nome == "pc":
        from .pc import PlataformaPC
        return PlataformaPC()
    raise ValueError(f"plataforma desconhecida: {nome!r} (usa 'pc' ou 'pi')")
