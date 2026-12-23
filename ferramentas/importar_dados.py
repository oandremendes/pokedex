"""Importa os dados base (nome, tipos, altura, peso) da PokéAPI para dados/criaturas.json.

Só acrescenta ou atualiza os dados factuais. O que já escreveste à mão
(ficha, pronúncia, categoria) fica como está.

    python -m ferramentas.importar_dados --de 1 --ate 151

Ainda não foi corrido contra a API verdadeira: confirma as primeiras entradas.
"""
from __future__ import annotations

import argparse
import json
import time
import urllib.request

from app import config

API = "https://pokeapi.co/api/v2"
TIPOS = {
    "normal": "Normal", "fire": "Fogo", "water": "Água", "grass": "Planta",
    "electric": "Elétrico", "ice": "Gelo", "fighting": "Lutador", "poison": "Veneno",
    "ground": "Terra", "flying": "Voador", "psychic": "Psíquico", "bug": "Inseto",
    "rock": "Pedra", "ghost": "Fantasma", "dragon": "Dragão", "dark": "Sombrio",
    "steel": "Aço", "fairy": "Fada",
}


def _ler(url: str) -> dict:
    pedido = urllib.request.Request(url, headers={"User-Agent": "dex-de-bolso"})
    with urllib.request.urlopen(pedido, timeout=30) as resposta:
        return json.load(resposta)


def _nome(especie: dict, recurso: str) -> str:
    for entrada in especie.get("names", []):
        if entrada["language"]["name"] == "en":
            return entrada["name"]
    return recurso.capitalize()


def base(ident: int) -> dict:
    pokemon = _ler(f"{API}/pokemon/{ident}")
    especie = _ler(f"{API}/pokemon-species/{ident}")
    tipos = sorted(pokemon["types"], key=lambda t: t["slot"])
    return {
        "id": ident,
        "nome": _nome(especie, pokemon["name"]),
        "tipos": [TIPOS.get(t["type"]["name"], t["type"]["name"].capitalize()) for t in tipos],
        "altura_m": pokemon["height"] / 10,   # a API dá decímetros
        "peso_kg": pokemon["weight"] / 10,    # a API dá hectogramas
    }


def main() -> int:
    p = argparse.ArgumentParser(description="Importa os dados base da PokéAPI.")
    p.add_argument("--de", type=int, default=1)
    p.add_argument("--ate", type=int, default=151)
    args = p.parse_args()

    caminho = config.FICHEIRO_CRIATURAS
    atuais = {}
    if caminho.exists():
        atuais = {e["id"]: e for e in json.loads(caminho.read_text(encoding="utf-8"))}

    for ident in range(args.de, args.ate + 1):
        novo = base(ident)
        antigo = atuais.get(ident, {})
        atuais[ident] = {
            "id": ident,
            "nome": novo["nome"],
            "pronuncia": antigo.get("pronuncia", novo["nome"]),
            "categoria": antigo.get("categoria", ""),
            "tipos": novo["tipos"],
            "altura_m": novo["altura_m"],
            "peso_kg": novo["peso_kg"],
            "ficha": antigo.get("ficha", ""),
        }
        print(f"{ident:03d} {novo['nome']}")
        time.sleep(0.2)  # sem pressa: a API é gratuita

    ordenadas = [atuais[i] for i in sorted(atuais)]
    caminho.write_text(json.dumps(ordenadas, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(ordenadas)} entradas em {caminho}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
