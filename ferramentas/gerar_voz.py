"""Gera dados/audio/NNN.ogg para cada ficha: texto -> voz -> efeitos -> ficheiro.

Exemplos (a partir da pasta do projeto):
    python -m ferramentas.gerar_voz --so-texto              mostra o que seria dito
    python -m ferramentas.gerar_voz --ids 1,4,7,25,39       só as fichas de teste
    python -m ferramentas.gerar_voz --todos                 as fichas todas
    python -m ferramentas.gerar_voz --motor sopro --ids 25  compara outro motor
    python -m ferramentas.gerar_voz --motor gravado --todos usa as tuas gravações
    python -m ferramentas.gerar_voz --ids 25 --sem-efeitos --saida testes/limpo
"""
from __future__ import annotations

import argparse
import sys
import tomllib
from pathlib import Path

from app import config
from app.dados import ErroDados, carregar

from . import texto as texto_mod

RAIZ = config.RAIZ


def ler_config(caminho: Path) -> dict:
    with open(caminho, "rb") as f:
        return tomllib.load(f)


def escolher(criaturas, ids: str | None, todos: bool):
    if todos:
        return criaturas
    if not ids:
        raise SystemExit("indica --ids 1,4,7 ou --todos")
    pedidos = {int(parte) for parte in ids.split(",") if parte.strip()}
    conhecidos = {c.id for c in criaturas}
    em_falta = sorted(pedidos - conhecidos)
    if em_falta:
        raise SystemExit(f"não há fichas com os números: {', '.join(map(str, em_falta))}")
    return [c for c in criaturas if c.id in pedidos]


def main(argumentos: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Gera a voz das fichas.")
    p.add_argument("--config", default=str(RAIZ / "voz.toml"))
    p.add_argument("--ids", help="números separados por vírgulas, por exemplo 1,4,7")
    p.add_argument("--todos", action="store_true")
    p.add_argument("--motor", help="chatterbox, sopro ou gravado (por omissão, o de voz.toml)")
    p.add_argument("--amostra", help="gravação de referência (por omissão, a de voz.toml)")
    p.add_argument("--saida", help="pasta de destino (por omissão, dados/audio)")
    p.add_argument("--sem-efeitos", action="store_true", help="guarda a voz limpa, para comparar")
    p.add_argument("--so-texto", action="store_true", help="mostra as frases e não gera áudio")
    args = p.parse_args(argumentos)

    cfg = ler_config(Path(args.config))
    try:
        criaturas = carregar()
    except ErroDados as erro:
        print(f"Erro nos dados: {erro}", file=sys.stderr)
        return 1

    fala = cfg.get("fala", {})
    modelo = fala.get("modelo_frase", "{nome}. {ficha}")
    sem_categoria = fala.get("modelo_sem_categoria", "{nome}. {ficha}")

    if args.so_texto:
        for criatura in (criaturas if not args.ids else escolher(criaturas, args.ids, False)):
            print(f"{criatura.numero}: {texto_mod.frase(criatura, modelo, sem_categoria)}")
        return 0

    escolhidas = escolher(criaturas, args.ids, args.todos)

    # Importados só agora: o --so-texto funciona sem bibliotecas de áudio.
    from . import efeitos, motores

    cfg_motor = cfg.get("motor", {})
    nome_motor = args.motor or cfg_motor.get("nome", "chatterbox")
    amostra = Path(args.amostra or cfg_motor.get("amostra", "voz/amostra.wav"))
    if not amostra.is_absolute():
        amostra = RAIZ / amostra
    destino = Path(args.saida) if args.saida else config.PASTA_AUDIO

    try:
        motor = motores.criar(nome_motor, cfg_motor.get(nome_motor, {}), amostra,
                              cfg_motor.get("dispositivo", "cuda"))
    except motores.ErroMotor as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 1

    falhas = 0
    for criatura in escolhidas:
        dito = texto_mod.frase(criatura, modelo, sem_categoria)
        try:
            amostras, taxa = motor.sintetizar(dito, criatura)
        except motores.ErroMotor as erro:
            print(f"{criatura.numero} {criatura.nome}: {erro}", file=sys.stderr)
            falhas += 1
            continue
        if not args.sem_efeitos:
            amostras = efeitos.aplicar(amostras, taxa, cfg.get("efeitos"))
        caminho = destino / f"{criatura.numero}.ogg"
        efeitos.guardar_ogg(caminho, amostras, taxa)
        print(f"{criatura.numero} {criatura.nome}: {len(amostras) / taxa:.1f} s -> {caminho}")

    if falhas:
        print(f"{falhas} ficha(s) ficaram por gerar.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
