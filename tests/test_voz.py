import numpy as np
import pytest
import soundfile as sf

from app.dados import Criatura
from ferramentas import efeitos, gerar_voz, motores, texto

TAXA = 24000


def _voz_falsa(segundos=2.0):
    """Um sinal parecido com fala: tom com harmónicos e amplitude a variar."""
    t = np.arange(int(TAXA * segundos)) / TAXA
    onda = sum(np.sin(2 * np.pi * 140 * k * t) / k for k in range(1, 12))
    return (0.3 * onda * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t))).astype(np.float32)


def test_numeros_e_unidades_por_extenso():
    assert texto.normalizar("Mede 0,7 m e pesa 6,9 kg.") == "Mede zero vírgula sete metros e pesa seis vírgula nove quilos."
    assert texto.normalizar("Tem 1 m.") == "Tem um metro."
    assert texto.normalizar("São 16 ao todo.") == "São dezasseis ao todo."
    assert texto.por_extenso("6,0") == "seis"


def test_frase_usa_pronuncia_e_dispensa_categoria_vazia():
    com = Criatura(1, "Nome", "Nôme", ("Planta", "Veneno"), 0.7, 6.9, "Vive no campo.", "Semente")
    sem = Criatura(2, "Outro", "Outro", ("Fogo",), 1.0, 2.0, "Gosta de calor.")
    modelo, curto = "{nome}, o Pokémon {categoria}. {ficha}", "{nome}. {ficha}"
    assert texto.frase(com, modelo, curto) == "Nôme, o Pokémon Semente. Vive no campo."
    assert texto.frase(sem, modelo, curto) == "Outro. Gosta de calor."
    assert texto.frase(com, "{tipos}: {altura}") == "Planta e Veneno: zero vírgula sete metros"


def test_efeitos_devolvem_audio_valido_e_mais_lento():
    limpa = _voz_falsa()
    tratada = efeitos.aplicar(limpa, TAXA, {"bip": False})
    assert tratada.dtype == np.float32 and tratada.ndim == 1
    assert np.isfinite(tratada).all()
    assert np.max(np.abs(tratada)) <= 10 ** (-1.0 / 20) + 1e-3
    assert len(tratada) / len(limpa) == pytest.approx(1 / 0.95, rel=0.02)


def test_o_passa_banda_corta_graves_e_agudos():
    t = np.arange(TAXA * 2) / TAXA
    neutro = {"velocidade": 1.0, "tom_semitons": 0.0, "anel_mistura": 0.0, "bip": False,
              "compressao_racio": 1.0}

    # Um sinal com 80 Hz, 1 kHz e 8 kHz em partes iguais: no fim, o do meio domina.
    mistura = sum(np.sin(2 * np.pi * hz * t) for hz in (80, 1000, 8000)).astype(np.float32) / 3
    saida = efeitos.aplicar(mistura, TAXA, neutro)
    espetro = np.abs(np.fft.rfft(saida))
    freqs = np.fft.rfftfreq(len(saida), 1 / TAXA)
    pico = lambda hz: espetro[np.argmin(np.abs(freqs - hz))]
    assert pico(1000) > 5 * pico(80)
    assert pico(1000) > 3 * pico(8000)


def test_bips_acrescentam_duracao_e_o_ogg_le_se_de_volta(tmp_path):
    limpa = _voz_falsa(1.0)
    sem = efeitos.aplicar(limpa, TAXA, {"bip": False})
    com = efeitos.aplicar(limpa, TAXA, {"bip": True})
    assert len(com) > len(sem)

    caminho = tmp_path / "sub" / "001.ogg"
    efeitos.guardar_ogg(caminho, com, TAXA)
    lido, taxa = sf.read(str(caminho), dtype="float32")
    assert taxa == TAXA
    assert abs(len(lido) - len(com)) < TAXA * 0.05


def test_ficheiro_longo_escreve_sem_falhar(tmp_path):
    longo = _voz_falsa(40.0)
    caminho = tmp_path / "longo.ogg"
    efeitos.guardar_ogg(caminho, longo, TAXA)
    assert sf.info(str(caminho)).duration == pytest.approx(40.0, abs=0.1)


def test_estereo_e_silencio_nao_rebentam():
    estereo = np.stack([_voz_falsa(0.5), _voz_falsa(0.5)])
    assert efeitos.aplicar(estereo, TAXA).ndim == 1
    assert efeitos.aplicar(np.zeros(TAXA, dtype=np.float32), TAXA, {"bip": False}).shape[0] > 0


def test_motor_gravado_e_erros_claros(tmp_path):
    criatura = Criatura(7, "Nome", "Nome", ("Água",), 0.5, 9.0, "Texto.")
    sf.write(str(tmp_path / "007.wav"), _voz_falsa(0.5), TAXA)
    motor = motores.criar("gravado", {"pasta": str(tmp_path)}, tmp_path / "nada.wav", "cpu")
    amostras, taxa = motor.sintetizar("ignorado", criatura)
    assert taxa == TAXA and len(amostras) == TAXA // 2

    outra = Criatura(8, "Outra", "Outra", ("Água",), 0.5, 9.0, "Texto.")
    with pytest.raises(motores.ErroMotor, match="falta a gravação"):
        motor.sintetizar("ignorado", outra)
    with pytest.raises(motores.ErroMotor, match="amostra"):
        motores.criar("sopro", {}, tmp_path / "nada.wav", "cpu")
    with pytest.raises(motores.ErroMotor, match="desconhecido"):
        motores.criar("outro", {}, tmp_path / "nada.wav", "cpu")


def test_gerar_voz_de_ponta_a_ponta_com_gravacoes(tmp_path, capsys):
    gravacoes = tmp_path / "gravacoes"
    gravacoes.mkdir()
    for numero in ("001", "025"):
        sf.write(str(gravacoes / f"{numero}.wav"), _voz_falsa(1.0), TAXA)
    cfg = tmp_path / "voz.toml"
    cfg.write_text(
        '[fala]\nmodelo_frase = "{nome}. {ficha}"\n'
        f'[motor]\nnome = "gravado"\n[motor.gravado]\npasta = "{gravacoes.as_posix()}"\n'
        "[efeitos]\nbip = true\n", encoding="utf-8")
    saida = tmp_path / "audio"

    assert gerar_voz.main(["--config", str(cfg), "--ids", "1,25", "--saida", str(saida)]) == 0
    assert sorted(p.name for p in saida.iterdir()) == ["001.ogg", "025.ogg"]
    assert sf.info(str(saida / "025.ogg")).duration > 1.0

    # Uma ficha sem gravação é assinalada e o comando termina com erro.
    assert gerar_voz.main(["--config", str(cfg), "--ids", "1,4", "--saida", str(saida)]) == 1
    assert "falta a gravação" in capsys.readouterr().err


def test_so_texto_mostra_as_frases(capsys):
    assert gerar_voz.main(["--so-texto", "--ids", "25"]) == 0
    saida = capsys.readouterr().out
    assert saida.startswith("025: Picatchu, o Pokémon Rato.")
