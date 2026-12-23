# Dex de Bolso

Enciclopédia de bolso para um aparelho com Raspberry Pi Zero 2 W, ecrã de 2" (320×240),
botões físicos e altifalante. Mostra uma lista de criaturas e, ao abrir uma ficha,
recita-a com a tua voz.

A mesma aplicação corre no PC, numa janela, para programar sem o hardware.

## Estado

| Parte | Estado |
| --- | --- |
| Aplicação no PC (lista, ficha, volume) | Feita e testada (22 testes automáticos) |
| 5 fichas de exemplo | Feitas; faltam as outras 146 |
| Efeitos de voz e escrita dos .ogg | Feitos e testados com sinais de teste |
| Clonagem com Chatterbox e Sopro | Escrita a partir do código-fonte dos dois; **por correr** num ambiente com os modelos |
| Camada do Raspberry Pi (`app/plataforma/pi.py`) | Escrita; **por testar** em hardware |
| Importação da PokéAPI | Escrita; **por correr** contra a API |

## Correr no PC

Precisa de Python 3.11 ou mais recente.

```
pip install -r requirements.txt
python -m app.main
```

| Tecla | Botão | Na lista | Na ficha |
| --- | --- | --- | --- |
| Setas cima/baixo | Cima, baixo | Move uma linha | Criatura anterior ou seguinte |
| Setas esquerda/direita | Esquerda, direita | Salta 10 | Página do texto |
| Enter ou Z | A | Abre a ficha | Repete a voz |
| Backspace ou X | B | | Volta à lista |
| S | X | Muda o volume | |
| D | Y | Livre (fase 2) | |
| Esc | | Sai | Sai |

## Dados

`dados/criaturas.json` é uma lista de entradas como esta:

```
{
  "id": 25,
  "nome": "Pikachu",
  "pronuncia": "Picatchu",      como o nome deve ser dito (opcional)
  "categoria": "Rato",          opcional
  "tipos": ["Elétrico"],
  "altura_m": 0.4,
  "peso_kg": 6.0,
  "ficha": "Duas ou três frases."
}
```

- `dados/imagens/NNN.png`: a imagem de cada criatura, posta por ti. Sem ficheiro, a ficha
  mostra um cartão com o número.
- `dados/audio/NNN.ogg`: a voz de cada ficha, criada pelo gerador de voz.

## Voz

A voz é gerada fora do aparelho, uma vez por ficha. O aparelho só reproduz os ficheiros.

### 1. Gravar a amostra

Grava 1 a 2 minutos a ler em português de Portugal, numa sala silenciosa, no tom calmo que
queres ouvir no aparelho. Guarda como `voz/amostra.wav` (mono, 44,1 ou 48 kHz).
O clone copia o ritmo e a entoação da amostra, não só o timbre.

### 2. Instalar

```
pip install -r requirements-voz.txt
pip install chatterbox-tts      (com placa NVIDIA)
pip install -U sopro            (alternativa leve, também corre em CPU)
```

### 3. Ver o texto que vai ser dito

```
python -m ferramentas.gerar_voz --so-texto
```

Os números e as unidades saem por extenso e o nome usa o campo `pronuncia`.

### 4. Gerar as fichas de teste e ouvir

```
python -m ferramentas.gerar_voz --ids 1,4,7,25,39
python -m ferramentas.gerar_voz --ids 25 --sem-efeitos --saida testes/limpo
python -m ferramentas.gerar_voz --ids 25 --motor sopro --saida testes/sopro
```

Compara a voz limpa com a tratada, e um motor com o outro. Afina os efeitos em `voz.toml`
(secção `[efeitos]`) e a pronúncia dos nomes em `criaturas.json`, e repete.

### 5. Gerar tudo

```
python -m ferramentas.gerar_voz --todos
```

### Motores

| Motor | O que faz | Notas |
| --- | --- | --- |
| `chatterbox` | Clona a partir da amostra | Por omissão usa o modelo multilingue geral (`v3`). Para a variante pt-PT, descarrega `ResembleAI/Chatterbox-Multilingual-pt-pt` para uma pasta e preenche `pasta_modelo` e `ficheiro_t3` em `voz.toml`. A forma de carregar essa variante não está documentada: é o primeiro ponto a confirmar. |
| `sopro` | Clona a partir da amostra | Usa 5 a 20 segundos da amostra. Lê mal números e palavras estrangeiras; daí a normalização e o campo `pronuncia`. |
| `gravado` | Não clona | Usa gravações tuas, uma por ficha, em `voz/gravacoes/NNN.wav`, e aplica os efeitos. |

## No Raspberry Pi

```
pip install -r requirements.txt -r requirements-pi.txt
python -m app.main
```

A plataforma é detetada sozinha. Os pinos e a rotação do ecrã estão em `app/config.py`.
Para o som, o MAX98357A tem de estar configurado como placa de som do sistema.

## Estrutura

```
app/
  main.py            ciclo principal e troca de ecrãs
  ecras/             lista.py, ficha.py
  plataforma/        pc.py (janela e teclado), pi.py (SPI e GPIO)
  som.py, dados.py, ui.py, config.py, eventos.py
dados/               criaturas.json, imagens/, audio/
ferramentas/
  gerar_voz.py       comando principal da voz
  motores.py         chatterbox, sopro, gravado
  efeitos.py         cadeia de efeitos e escrita do .ogg
  texto.py           frase a dizer, números por extenso
  importar_dados.py  dados base da PokéAPI
tests/
voz.toml             definições da voz
```

## Testes

```
pip install -r requirements-dev.txt
python -m pytest
```

## Próximos passos

1. Gravar a amostra e gerar as 5 fichas de teste com os dois motores.
2. Confirmar como se carrega a variante pt-PT do Chatterbox.
3. Importar os dados base das 151 e escrever as fichas em falta.
4. Protótipo em breadboard e teste de `plataforma/pi.py`.
5. Ecrã de definições (brilho) e arranque automático no Pi.
