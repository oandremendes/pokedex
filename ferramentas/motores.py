"""Motores de voz: cada um recebe texto e devolve (amostras mono float32, taxa em Hz).

Os modelos só são importados quando o motor é escolhido, para que o resto do
projeto corra sem placa gráfica nem PyTorch.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import soundfile as sf

from app.dados import Criatura


class ErroMotor(RuntimeError):
    pass


def _para_numpy(wav) -> np.ndarray:
    return wav.squeeze().detach().cpu().numpy().astype(np.float32)


class MotorChatterbox:
    """Clonagem com o Chatterbox multilingue (pede placa gráfica NVIDIA).

    Sem `pasta_modelo`, descarrega o modelo geral indicado em `modelo` ("v3").
    Para a variante afinada para pt-PT, descarrega o repositório
    ResembleAI/Chatterbox-Multilingual-pt-pt para uma pasta e indica-a em
    `pasta_modelo`, com o nome do ficheiro .safetensors em `ficheiro_t3`.
    """

    def __init__(self, cfg: dict, amostra: Path, dispositivo: str):
        try:
            from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        except ImportError as erro:
            raise ErroMotor("falta o Chatterbox: pip install chatterbox-tts") from erro
        pasta = cfg.get("pasta_modelo") or ""
        if pasta:
            self.modelo = ChatterboxMultilingualTTS.from_local(
                pasta, dispositivo, t3_model=cfg.get("ficheiro_t3") or None)
        else:
            self.modelo = ChatterboxMultilingualTTS.from_pretrained(
                device=dispositivo, t3_model=cfg.get("modelo") or "v3")
        self.exagero = float(cfg.get("exagero", 0.5))
        self.cfg_peso = float(cfg.get("cfg", 0.5))
        # A amostra é analisada uma só vez e serve para todas as fichas.
        self.modelo.prepare_conditionals(str(amostra), exaggeration=self.exagero)

    def sintetizar(self, texto: str, criatura: Criatura) -> tuple[np.ndarray, int]:
        wav = self.modelo.generate(texto, language_id="pt", exaggeration=self.exagero,
                                   cfg_weight=self.cfg_peso)
        return _para_numpy(wav), int(self.modelo.sr)


class MotorSopro:
    """Clonagem com o Sopro (leve; corre em CPU ou em placa gráfica)."""

    def __init__(self, cfg: dict, amostra: Path, dispositivo: str):
        try:
            from sopro import SoproTTS
        except ImportError as erro:
            raise ErroMotor("falta o Sopro: pip install -U sopro") from erro
        self.amostra = str(amostra)
        self.tts = SoproTTS.from_pretrained(
            cfg.get("modelo") or "samuel-vitorino/sopro-v2-turbo", device=dispositivo)

    def sintetizar(self, texto: str, criatura: Criatura) -> tuple[np.ndarray, int]:
        wav = self.tts.synthesize(texto, ref_audio_path=self.amostra, lang="pt")
        return _para_numpy(wav), int(self.tts.sample_rate)


class MotorGravado:
    """Sem clonagem: usa gravações tuas, uma por ficha, em voz/gravacoes/NNN.wav."""

    def __init__(self, cfg: dict, amostra: Path, dispositivo: str):
        self.pasta = Path(cfg.get("pasta") or "voz/gravacoes")

    def sintetizar(self, texto: str, criatura: Criatura) -> tuple[np.ndarray, int]:
        caminho = self.pasta / f"{criatura.numero}.wav"
        if not caminho.exists():
            raise ErroMotor(f"falta a gravação {caminho}")
        amostras, taxa = sf.read(str(caminho), dtype="float32", always_2d=False)
        return amostras, int(taxa)


MOTORES = {"chatterbox": MotorChatterbox, "sopro": MotorSopro, "gravado": MotorGravado}
PRECISAM_DE_AMOSTRA = {"chatterbox", "sopro"}


def criar(nome: str, cfg: dict, amostra: Path, dispositivo: str):
    if nome not in MOTORES:
        raise ErroMotor(f"motor desconhecido: {nome!r} (há {', '.join(MOTORES)})")
    if nome in PRECISAM_DE_AMOSTRA and not Path(amostra).exists():
        raise ErroMotor(f"não encontrei a amostra de voz em {amostra}")
    return MOTORES[nome](cfg, Path(amostra), dispositivo)
