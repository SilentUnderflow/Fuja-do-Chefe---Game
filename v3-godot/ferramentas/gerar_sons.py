"""Cria os sons novos (chuva, trovão, teclado...) só com a biblioteca padrão."""
import math
import random
import wave
from array import array
from pathlib import Path

PASTA, TAXA = Path(__file__).parent.parent / "sons", 22050
TAU = 2 * math.pi


def chuva(t, r, m):
    m[0] += (r.uniform(-1, 1) - m[0]) * .55
    return m[0] * .4 + (r.uniform(-.7, .7) if r.random() < .004 else 0)


def vento(t, r, m):
    m[0] += (r.uniform(-1, 1) - m[0]) * (.03 + .02 * math.sin(TAU * t / 6))
    return m[0] * 2.2 * (.6 + .4 * math.sin(TAU * t / 6 + 1))


def trovao(t, r, m):
    m[0] += (r.uniform(-1, 1) - m[0]) * (.05 + .3 * math.exp(-t * 6))
    return m[0] * 3 * math.exp(-t * 1.3) * (.7 + .3 * math.sin(t * 17))


def tecla(t, r, m):
    return r.uniform(-1, 1) * math.exp(-t * 160) * .8 + math.sin(TAU * 1700 * t) * math.exp(-t * 200) * .3


def mensagem(t, r, m):
    n = 988 if t < .09 else 1319
    return math.sin(TAU * n * t) * math.exp(-(t % .09 if t < .09 else t - .09) * 9) * .45


def item(t, r, m):
    n = (659, 880, 1175)[min(2, int(t / .07))]
    return (1 if math.sin(TAU * n * t) > 0 else -1) * math.exp(-t * 7) * .22


def tensao(t, r, m):                      # nota grave que respira; usada na névoa e na fuga
    b = sum(math.sin(TAU * f * t) * a for f, a in ((55, .5), (58.25, .35), (82.5, .2), (110.25, .12)))
    return b * (.55 + .45 * math.sin(TAU * t / 4)) * .55


def perseguicao(t, r, m):                 # baixo e bateria a 150 bpm
    b = t / .2
    i, f = int(b) % 16, (b % 1) * .2
    nota = (55, 55, 82.4, 55, 65.4, 55, 77.8, 73.4)[i % 8] * (1 if i < 8 else 1.122)
    s = (1 if math.sin(TAU * nota * f) > 0 else -1) * math.exp(-f * 9) * .22
    if i % 4 == 0:
        s += math.sin(TAU * 60 * math.exp(-f * 14) * f * 2) * math.exp(-f * 16) * .7
    if i % 4 == 2:
        s += r.uniform(-1, 1) * math.exp(-f * 26) * .35
    return s + r.uniform(-1, 1) * math.exp(-f * 90) * .12


RECEITAS = {"chuva": (chuva, 4, True), "vento": (vento, 6, True), "trovao": (trovao, 3, False), "tecla": (tecla, .06, False),
            "mensagem": (mensagem, .5, False), "item": (item, .4, False), "tensao": (tensao, 4, False),
            "perseguicao": (perseguicao, 3.2, False)}
for k, (nome, (f, dur, emenda)) in enumerate(RECEITAS.items()):
    r, m, sobra = random.Random(k), [0.0], TAXA // 4 if emenda else 0
    a = [f(i / TAXA, r, m) for i in range(int(dur * TAXA) + sobra)]
    for i in range(sobra):
        a[i] = a[i] * i / sobra + a[len(a) - sobra + i] * (1 - i / sobra)
    a = a[:len(a) - sobra] if sobra else a
    with wave.open(str(PASTA / f"{nome}.wav"), "wb") as w:
        w.setparams((1, 2, TAXA, 0, "NONE", ""))
        w.writeframes(array("h", (int(max(-1, min(1, v)) * 30000) for v in a)).tobytes())
    print("ok:", nome)
