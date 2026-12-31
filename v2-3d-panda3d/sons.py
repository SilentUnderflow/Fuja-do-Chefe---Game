"""Efeitos sonoros gerados por código na primeira vez que o jogo abre."""
import math
import random
import wave
from array import array
from pathlib import Path

from panda3d.core import Filename

PASTA = Path(__file__).with_name("sons")
TAXA = 22050


def _agua(t, r, memoria):
    memoria[0] += (r.uniform(-1, 1) - memoria[0]) * 0.35
    return memoria[0] * 0.5


def _ding(t, r, m):
    nota = 880 if t < 0.35 else 660
    local = t if t < 0.35 else t - 0.35
    return math.sin(2 * math.pi * nota * t) * math.exp(-local * 6) * 0.6


def _passo(t, r, m):
    m[0] += (r.uniform(-1, 1) - m[0]) * 0.15
    return (m[0] * 1.6 + math.sin(2 * math.pi * 70 * t)) * math.exp(-t * 38) * 0.7


def _ronco(t, r, m):
    m[0] += (r.uniform(-1, 1) - m[0]) * 0.12
    if t < 1.1:                             # puxa o ar tremendo
        tremor = 0.5 + 0.5 * math.sin(2 * math.pi * 27 * t)
        return m[0] * tremor * math.sin(math.pi * t / 1.1) * 1.8
    f = (t - 1.1) / 0.9                     # solta assobiando
    return math.sin(2 * math.pi * (620 - 180 * f) * t) * math.sin(math.pi * min(1, f)) * 0.1


def _grito(t, r, m):
    m[0] += (190 + 130 * math.sin(math.pi * min(1, t / 0.7))) / TAXA
    onda = 2 * (m[0] % 1) - 1
    return (onda * 0.5 + r.uniform(-0.12, 0.12)) * math.sin(math.pi * min(1, t / 0.8)) * 0.9


def _premio(t, r, m):
    nota = (523, 659, 784, 1047)[min(3, int(t / 0.1))]
    return math.sin(2 * math.pi * nota * t) * math.exp(-max(0, t - 0.3) * 6) * 0.4


RECEITAS = {"agua": (_agua, 3.0), "ding": (_ding, 1.0), "passo": (_passo, 0.16),
            "ronco": (_ronco, 2.0), "grito": (_grito, 0.8), "premio": (_premio, 0.8)}


def _gerar(nome):
    funcao, duracao = RECEITAS[nome]
    sorteio, memoria = random.Random(5), [0.0]
    amostras = [funcao(i / TAXA, sorteio, memoria) for i in range(int(duracao * TAXA))]
    if nome == "agua":                      # emenda o fim no começo, sem estalo
        n = TAXA // 4
        for i in range(n):
            amostras[i] = amostras[i] * i / n + amostras[len(amostras) - n + i] * (1 - i / n)
        amostras = amostras[:-n]
    dados = array("h", (int(max(-1, min(1, a)) * 30000) for a in amostras))
    with wave.open(str(PASTA / f"{nome}.wav"), "wb") as arquivo:
        arquivo.setnchannels(1)
        arquivo.setsampwidth(2)
        arquivo.setframerate(TAXA)
        arquivo.writeframes(dados.tobytes())


class Sons:
    def __init__(self, base):
        PASTA.mkdir(exist_ok=True)
        self.sons = {}
        for nome in RECEITAS:
            if not (PASTA / f"{nome}.wav").exists():
                _gerar(nome)
            caminho = Filename.fromOsSpecific(str(PASTA / f"{nome}.wav"))
            self.sons[nome] = base.loader.loadSfx(caminho)
        for nome in ("agua", "ronco"):
            self.sons[nome].setLoop(True)
        self.tocando = set()

    def tocar(self, nome, volume=1.0):
        self.sons[nome].setVolume(max(0.0, min(1.0, volume)))
        self.sons[nome].play()

    def continuo(self, nome, volume):
        """Mantém um som em repetição; volume 0 desliga."""
        som = self.sons[nome]
        if volume <= 0.01:
            if nome in self.tocando:
                som.stop()
                self.tocando.discard(nome)
            return
        som.setVolume(min(1.0, volume))
        if nome not in self.tocando:
            som.play()
            self.tocando.add(nome)
