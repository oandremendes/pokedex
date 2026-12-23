"""Cadeia de efeitos que dá à voz o timbre de máquina, e escrita do ficheiro .ogg.

Todos os valores vêm de voz.toml, secção [efeitos]; muda-os lá e volta a gerar.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import soundfile as sf
from pedalboard import Compressor, HighpassFilter, LowpassFilter, Pedalboard, time_stretch

PREDEFINIDOS = {
    "velocidade": 0.95,
    "tom_semitons": -2.0,
    "anel_hz": 50.0,
    "anel_mistura": 0.2,
    "passa_alto_hz": 300.0,
    "passa_baixo_hz": 3400.0,
    "compressao_racio": 4.0,
    "compressao_limiar_db": -18.0,
    "bip": True,
    "bip_hz": 880.0,
    "bip_ms": 90,
    "pico_db": -1.0,
}


def _mono(amostras: np.ndarray) -> np.ndarray:
    amostras = np.asarray(amostras, dtype=np.float32)
    if amostras.ndim == 2:  # (canais, amostras) ou (amostras, canais)
        eixo = 0 if amostras.shape[0] < amostras.shape[1] else 1
        amostras = amostras.mean(axis=eixo)
    return np.ascontiguousarray(amostras.reshape(-1))


def _normalizar(amostras: np.ndarray, pico_db: float) -> np.ndarray:
    pico = float(np.max(np.abs(amostras))) if amostras.size else 0.0
    if pico < 1e-6:
        return amostras
    return (amostras * (10 ** (pico_db / 20) / pico)).astype(np.float32)


def _anel(amostras: np.ndarray, taxa: int, hz: float, mistura: float) -> np.ndarray:
    """Modulação em anel: multiplica a voz por uma sinusoide lenta (vibração metálica)."""
    if mistura <= 0 or hz <= 0:
        return amostras
    t = np.arange(amostras.size, dtype=np.float32) / taxa
    portadora = np.sin(2 * np.pi * hz * t).astype(np.float32)
    return ((1 - mistura) * amostras + mistura * amostras * portadora).astype(np.float32)


def _bip(taxa: int, hz: float, ms: int, nivel: float = 0.35) -> np.ndarray:
    n = int(taxa * ms / 1000)
    t = np.arange(n, dtype=np.float32) / taxa
    rampa = min(n // 4, int(taxa * 0.008))
    envolvente = np.ones(n, dtype=np.float32)
    if rampa > 0:
        envolvente[:rampa] = np.linspace(0, 1, rampa, dtype=np.float32)
        envolvente[-rampa:] = np.linspace(1, 0, rampa, dtype=np.float32)
    return (nivel * np.sin(2 * np.pi * hz * t) * envolvente).astype(np.float32)


def aplicar(amostras: np.ndarray, taxa: int, opcoes: dict | None = None) -> np.ndarray:
    """Recebe voz limpa (mono ou estéreo) e devolve mono float32 já com os efeitos."""
    cfg = {**PREDEFINIDOS, **(opcoes or {})}
    voz = _normalizar(_mono(amostras), -3.0)
    if voz.size == 0:
        return voz

    if cfg["velocidade"] != 1.0 or cfg["tom_semitons"] != 0.0:
        voz = time_stretch(
            voz[np.newaxis, :], float(taxa),
            stretch_factor=float(cfg["velocidade"]),
            pitch_shift_in_semitones=float(cfg["tom_semitons"]),
        )[0]

    voz = _anel(voz, taxa, float(cfg["anel_hz"]), float(cfg["anel_mistura"]))

    limite = taxa / 2 - 100
    cadeia = Pedalboard([
        # dois filtros de cada tipo: o corte fica mais marcado, como num altifalante pequeno
        HighpassFilter(cutoff_frequency_hz=float(cfg["passa_alto_hz"])),
        HighpassFilter(cutoff_frequency_hz=float(cfg["passa_alto_hz"])),
        LowpassFilter(cutoff_frequency_hz=min(float(cfg["passa_baixo_hz"]), limite)),
        LowpassFilter(cutoff_frequency_hz=min(float(cfg["passa_baixo_hz"]), limite)),
        Compressor(threshold_db=float(cfg["compressao_limiar_db"]), ratio=float(cfg["compressao_racio"]),
                   attack_ms=5.0, release_ms=120.0),
    ])
    voz = cadeia(voz[np.newaxis, :], float(taxa))[0]
    voz = _normalizar(voz, float(cfg["pico_db"]))

    if cfg["bip"]:
        pausa = np.zeros(int(taxa * 0.12), dtype=np.float32)
        entrada = _bip(taxa, float(cfg["bip_hz"]), int(cfg["bip_ms"]))
        saida = _bip(taxa, float(cfg["bip_hz"]) * 0.75, int(cfg["bip_ms"]))
        voz = np.concatenate([entrada, pausa, voz, pausa, saida])

    return np.clip(voz, -1.0, 1.0).astype(np.float32)


def guardar_ogg(caminho: Path, amostras: np.ndarray, taxa: int) -> None:
    """Escreve OGG Vorbis aos bocados (ficheiros longos de uma vez fazem falhar a libsndfile)."""
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    bloco = taxa * 2
    with sf.SoundFile(str(caminho), "w", samplerate=taxa, channels=1, format="OGG", subtype="VORBIS") as f:
        for inicio in range(0, len(amostras), bloco):
            f.write(amostras[inicio:inicio + bloco])
