"""Desenha a arte do jogo em pixel art e salva em v3-godot/arte/*.png.

Rode com:  .venv/Scripts/python v3-godot/ferramentas/gerar_arte.py
ATENÇÃO: rodar de novo sobrescreve os PNGs. Se você editou algum à mão,
passe só os nomes que quer refazer, por exemplo:  gerar_arte.py chefe icones
"""
import math
import os
import random
import sys
from pathlib import Path

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
import pygame  # noqa: E402

ARTE = Path(__file__).parent.parent / "arte"
L, A = 48, 64                       # tamanho de cada quadro de personagem
FRENTE, LADO, COSTAS = 0, 1, 2      # colunas da folha


def nova(w, h):
    return pygame.Surface((w, h), pygame.SRCALPHA)


def salvar(img, nome):
    pygame.image.save(img, str(ARTE / f"{nome}.png"))


def tons(cor):
    """Contorno, sombra, médio e luz. A sombra puxa para o roxo, a luz para o amarelo."""
    r, g, b = cor
    def c(k, dr=0, dg=0, db=0):
        return tuple(max(0, min(255, int(v * k + d))) for v, d in ((r, dr), (g, dg), (b, db)))
    return c(0.24, 6, 0, 12), c(0.66, 0, -4, 8), cor, c(1.16, 16, 12, 0)


# ---------- formas (conjuntos de pixels) ----------
def elipse(cx, cy, rx, ry):
    return {(x, y) for x in range(int(cx - rx) - 1, int(cx + rx) + 2) for y in range(int(cy - ry) - 1, int(cy + ry) + 2)
            if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1}


def ret(x0, y0, x1, y1):
    return {(x, y) for x in range(round(x0), round(x1)) for y in range(round(y0), round(y1))}


def poli(pontos):
    xs, ys = [p[0] for p in pontos], [p[1] for p in pontos]
    s = set()
    for y in range(int(min(ys)), int(max(ys)) + 1):
        for x in range(int(min(xs)), int(max(xs)) + 1):
            px, py, dentro = x + .5, y + .5, False
            for (ax, ay), (bx, by) in zip(pontos, pontos[1:] + pontos[:1]):
                if (ay > py) != (by > py) and px < (bx - ax) * (py - ay) / (by - ay) + ax:
                    dentro = not dentro
            if dentro:
                s.add((x, y))
    return s


def membro(a, b, ra, rb):
    """Cápsula entre dois pontos: braços e pernas."""
    s, n = set(), max(2, int(math.dist(a, b)))
    for i in range(n + 1):
        f = i / n
        s |= elipse(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, ra + (rb - ra) * f, ra + (rb - ra) * f)
    return s


class Quadro:
    def __init__(self, w=L, h=A):
        self.w, self.h, self.px = w, h, {}

    def parte(self, s, cor, luz=2, contorno=True):
        esc, som, med, cla = tons(cor)
        if contorno:
            for x, y in s:
                for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    p = (x + d[0], y + d[1])
                    if p not in s:
                        self.px[p] = esc
        for x, y in s:
            if (x + luz, y + luz) not in s or (x, y + luz + 1) not in s:
                c = som
            elif (x - 1, y - 1) not in s or (x - luz + 1, y - luz) not in s:
                c = cla
            else:
                c = med
            self.px[x, y] = c

    def pontos(self, s, cor):
        for p in s:
            self.px[p] = cor

    def colar(self, img, x0, y0, dy=0):
        for (x, y), c in self.px.items():
            if 0 <= x < self.w and 0 <= y + dy < self.h:
                img.set_at((x0 + x, y0 + y + dy), c)


PRETO, BRANCO = (26, 20, 32), (248, 246, 236)


def cabeca(q, v, cx, cy, g, humor="normal", inclina=0):
    """g = ficha do personagem. humor: normal, bravo, dorme, grita."""
    pele = (226, 92, 72) if humor in ("bravo", "grita") else g["pele"]
    cx += inclina
    rx, ry = g.get("cabeca", (8.5, 9))
    if g.get("cabelo") == "longo" and v != FRENTE:
        q.parte(elipse(cx - (2 if v == LADO else 0), cy + 5, rx, ry + 2), g["cor_cabelo"])
    elif g.get("cabelo") == "longo":
        q.parte(elipse(cx, cy + 4, rx + 1.5, ry + 1), g["cor_cabelo"])
    if v != LADO:
        for l in (-1, 1):
            q.parte(elipse(cx + l * rx, cy + 1, 2, 2.6), pele)
    q.parte(elipse(cx, cy, rx, ry), pele, 3)
    if v == LADO:
        q.parte(elipse(cx - 1, cy + 1, 2, 2.6), pele, 1)
        q.parte(elipse(cx + rx, cy + 2, 2.6, 2.2), pele, 1)
    # cabelo
    cc, tipo = g.get("cor_cabelo", PRETO), g.get("cabelo", "curto")
    if tipo == "careca":
        if v == COSTAS:
            q.parte(elipse(cx, cy + 3, rx, 4) , cc)
        elif v == LADO:
            q.parte(elipse(cx - 5.5, cy + 2, 3.4, 4), cc)
        else:
            for l in (-1, 1):
                q.parte(elipse(cx + l * (rx - .5), cy - 1, 2, 3.4), cc)
        q.pontos(ret(cx - 3, cy - 7, cx, cy - 6), BRANCO)
    elif v == COSTAS:
        q.parte(elipse(cx, cy - 1, rx + 1, ry), cc, 3)
    else:
        topo = {p for p in elipse(cx - (1.5 if v == LADO else 0), cy - 1, rx + 1, ry) if p[1] < cy - 3
                or (v == LADO and p[0] < cx - 3)}
        q.parte(topo, cc)
        if tipo in ("curto", "topete"):
            alto = 3 if tipo == "topete" else 1
            q.parte(poli([(cx - 5, cy - 6), (cx + 1, cy - 8 - alto * 2), (cx + 8, cy - 8 - alto), (cx + 7, cy - 4)]), cc)
    if tipo == "coque" or g.get("lenco"):
        q.parte(elipse(cx - (5 if v == LADO else 0), cy - ry - 1, 4, 3.4), g.get("lenco") or cc)
    if g.get("bone"):
        q.parte({p for p in elipse(cx, cy - 2, rx + 1, ry) if p[1] < cy - 3}, g["bone"])
        if v == FRENTE:
            q.parte(ret(cx - 7, cy - 4, cx + 7, cy - 2), g["bone"], 1)
        elif v == LADO:
            q.parte(ret(cx + 2, cy - 4, cx + 13, cy - 2), g["bone"], 1)
    if v == COSTAS:
        return
    olhos = [(cx - 4, 1), (cx + 4, -1)] if v == FRENTE else [(cx + 5, -1)]
    for ox, l in olhos:
        ox = round(ox)
        if humor == "dorme":
            q.pontos({(ox - 2, cy + 1), (ox - 1, cy + 2), (ox, cy + 2), (ox + 1, cy + 1)}, PRETO)
            continue
        bravo = humor in ("bravo", "grita")
        q.pontos(ret(ox - 2, cy - 1, ox + 2, cy + (4 if bravo else 3)), BRANCO)
        q.pontos(ret(ox - (0 if v == LADO else 1), cy, ox + 1 + (v == LADO), cy + 3), PRETO)
        for k in range(-3, 3):               # sobrancelha
            sobe = round(l * k * .5) if bravo else 0
            q.pontos({(ox + k, round(cy - 3 + sobe)), (ox + k, round(cy - 3 + sobe) - (1 if bravo else 0))}, tons(cc)[0])
    if g.get("oculos"):
        for ox, _ in olhos:
            borda = ret(ox - 4, cy - 2, ox + 4, cy + 4) - ret(ox - 3, cy - 1, ox + 3, cy + 3)
            q.pontos(borda, PRETO)
    bx = cx + (6 if v == LADO else 0)
    if humor == "grita":
        q.parte(elipse(bx, cy + 7, 3 if v == LADO else 5, 4), (90, 16, 30), 1)
        q.pontos(ret(bx - 3, cy + 4, bx + 3, cy + 5), BRANCO)
        if v == FRENTE:
            q.pontos(ret(bx - 2, cy + 8, bx + 2, cy + 10), (230, 90, 100))
    elif humor == "dorme":
        q.pontos(ret(bx - 1, cy + 5, bx + 2, cy + 7), (90, 16, 30))
    else:
        q.pontos(ret(bx - 2, cy + 6, bx + 2, cy + 7), tons(pele)[0])
    if v == FRENTE:
        q.pontos({(cx, cy + 3), (cx + 1, cy + 3), (cx + 1, cy + 2)}, tons(pele)[1])
    if g.get("bigode"):
        w = 4 if v == LADO else 7
        q.parte(poli([(bx - w, cy + 7), (bx - w + 2, cy + 3), (bx + w - 1, cy + 3), (bx + w + 1, cy + 7), (bx, cy + 5)]), g["bigode"], 1)


def corpo_em_pe(g, v, passo=None, humor="normal", corre=False, sobe=0, braco="solto"):
    """Um personagem de pé. passo = fase da caminhada (0 a 1) ou None parado."""
    q = Quadro()
    cx, chao = 24, 61
    f = 0 if passo is None else passo * 2 * math.pi
    ampl = 0 if passo is None else (9 if corre else 6)
    pulo = 0 if passo is None else abs(math.sin(f)) * (3 if corre else 1.5)
    larg, bar = g.get("largura", 8), g.get("barriga", 0)
    quadril, ombro = chao - 17 - pulo + sobe, chao - 34 - pulo + sobe
    inc = (4 if corre else 1) if v == LADO and passo is not None else 0
    calca, roupa, pele = g["calca"], g["roupa"], g["pele"]
    sapato = g.get("sapato", (58, 40, 40))

    def perna(l):
        fase = f + (math.pi if l > 0 else 0)
        s, c = math.sin(fase), math.cos(fase)
        if v == LADO:
            pe = (cx + s * ampl * 1.25, chao - 2 - max(0, c) * ampl * .7)
            joelho = ((cx + pe[0]) / 2 + 2.5 + max(0, c) * 2, (quadril + pe[1]) / 2)
            q.parte(membro((cx, quadril), joelho, 4, 3.4) | membro(joelho, pe, 3.4, 2.8), calca)
            q.parte(elipse(pe[0] + 2.5, pe[1] + 1, 5, 2.8), sapato, 1)
        else:
            alt = max(0, s) * ampl * .8
            x = cx + l * (larg * .55)
            q.parte(membro((x, quadril), (x + l, chao - 3 - alt), 4, 3.2), calca)
            q.parte(elipse(x + l * 1.5, chao - 1.5 - alt, 4.4, 2.8), sapato, 1)

    def braco_(l):
        s = math.sin(f + (0 if l > 0 else math.pi))
        if v == LADO:
            o = (cx + inc - 1, ombro + 4)
            if braco == "alto":
                cot, mao = (o[0] + 5, o[1] - 5), (o[0] + 9 + l, o[1] - 13)
            else:
                cot = (o[0] - s * ampl * .7 - 1, o[1] + 7)
                mao = (cot[0] + 4 + max(0, -s) * 4, cot[1] + 5 - (5 if corre else 0))
        else:
            o = (cx + l * larg, ombro + 4)
            if braco == "alto":
                cot, mao = (o[0] + l * 6, o[1] - 3), (o[0] + l * 7, o[1] - 13 + l * 2)
            else:
                sobe_m = max(0, s) * ampl * (.9 if corre else .5)
                cot, mao = (o[0] + l * 3, o[1] + 6), (o[0] + l * 2.5, o[1] + 13 - sobe_m)
        q.parte(membro(o, cot, 3.6, 3) | membro(cot, mao, 3, 2.4), g.get("manga", roupa))
        q.parte(elipse(mao[0], mao[1], 2.8, 2.8), pele, 1)

    if v == LADO:
        braco_(-1)
    perna(-1)
    perna(1)
    if v == COSTAS or braco == "alto":
        pass
    # tronco
    tx = cx + inc * .5
    if v == LADO:
        tronco = poli([(tx - 7, ombro + 1), (tx + 5, ombro), (tx + 7 + bar, ombro + 10), (tx + 6 + bar, quadril + 2), (tx - 7, quadril + 2)])
        tronco |= elipse(tx + bar * .5, ombro + 11, 7 + bar * .7, 8)
    else:
        tronco = poli([(tx - larg, ombro + 1), (tx + larg, ombro + 1), (tx + larg + bar * .6, quadril + 2), (tx - larg - bar * .6, quadril + 2)])
        tronco |= elipse(tx, ombro + 11, larg + bar, 8.5) | elipse(tx, ombro + 4, larg + 1, 4)
    q.parte(tronco, roupa, 3)
    q.parte(ret(tx - larg - bar * .4 + (1 if v == LADO else 0), quadril, tx + larg + bar * .4, quadril + 2), g.get("cinto", (60, 42, 36)), 1)
    if v == FRENTE:
        if g.get("paleto"):
            q.parte(poli([(tx - 5, ombro), (tx + 5, ombro), (tx, ombro + 13)]), BRANCO, 1)
        if g.get("gravata"):
            voa = round(math.sin(f * 2) * 3) if corre else 0
            q.parte(poli([(tx - 2, ombro + 1), (tx + 2, ombro + 1), (tx + 3 + voa, ombro + 13), (tx + voa, ombro + 16), (tx - 3 + voa, ombro + 13)]), g["gravata"], 1)
        if g.get("cracha"):
            q.pontos({(tx - 4 + i // 2, ombro + i) for i in range(8)} | {(tx + 4 - i // 2, ombro + i) for i in range(8)}, (70, 120, 200))
            q.parte(ret(tx - 3, ombro + 8, tx + 3, ombro + 13), BRANCO, 1)
        if g.get("avental"):
            q.parte(ret(tx - 6, ombro + 5, tx + 6, quadril + 7), g["avental"])
    elif v == LADO and g.get("gravata"):
        voa = -8 if corre else 0
        q.parte(membro((tx + 5, ombro + 3), (tx + 8 + bar + voa, ombro + 12 + voa * .7), 1.8, 2.4), g["gravata"], 1)
    elif v == COSTAS and g.get("mochila"):
        q.parte(elipse(tx, ombro + 10, 7, 8), g["mochila"])
        q.parte(ret(tx - 4, ombro + 10, tx + 4, ombro + 15), g["mochila"], 1)
    if v == LADO:
        cabeca(q, v, cx + 2 + inc, ombro - 7, g, humor)
        braco_(1)
    else:
        if v == COSTAS:
            braco_(-1), braco_(1)
        cabeca(q, v, cx, round(ombro - 7), g, humor)
        if v == FRENTE:
            braco_(-1), braco_(1)
    if corre and humor == "bravo":            # fumaça saindo da cabeça
        k = int((passo or 0) * 6) % 3
        for l in ((-1, 1) if v != LADO else (-1,)):
            q.parte(elipse(cx + l * (12 + k), ombro - 14 - k * 2, 3 - k * .6, 2.6 - k * .5), (236, 232, 226), 1)
    return q


def dormindo(g, v, n):
    """Sentado no chão, cabeça caída e bolha no nariz."""
    q, cx, chao = Quadro(), 24, 61
    larg = g.get("largura", 8)
    if v == LADO:
        q.parte(membro((cx - 4, chao - 5), (cx + 13, chao - 4), 4.4, 3.4), g["calca"])
        q.parte(elipse(cx + 16, chao - 5, 3, 5), g.get("sapato", (58, 40, 40)), 1)
    else:
        for l in (-1, 1):
            q.parte(membro((cx + l * 4, chao - 5), (cx + l * 11, chao - 4), 4.4, 3.6), g["calca"])
            q.parte(elipse(cx + l * 13, chao - 3, 4, 3.4), g.get("sapato", (58, 40, 40)), 1)
    y = chao - 24 + n
    q.parte(elipse(cx, y + 11, larg + 1 + n * .5, 11), g["roupa"], 3)
    if v == COSTAS and g.get("mochila"):
        q.parte(elipse(cx, y + 11, 7, 8), g["mochila"])
    for l in ((1,) if v == LADO else (-1, 1)):
        q.parte(membro((cx + l * (larg if v != LADO else 1), y + 7), (cx + l * 6, chao - 7), 3.2, 2.8), g["roupa"])
        q.parte(elipse(cx + l * 6, chao - 6, 2.8, 2.6), g["pele"], 1)
    cabeca(q, v, cx + (3 if v == LADO else 1), y - 2, g, "dorme", 1)
    if v != COSTAS:
        r = 3 + n * 2.5
        bx = cx + (13 if v == LADO else 5) + r * .6
        bolha = elipse(bx, y + 2, r, r)
        q.pontos({p for p in bolha if any((p[0] + a, p[1] + b) not in bolha for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}, (150, 214, 240))
        q.pontos({(int(bx - 1), int(y + 1)), (int(bx - 2), int(y + 1))}, BRANCO)
    return q


def sentado(g, v, n):
    """Colega na cadeira, digitando. O pé do quadro é o chão."""
    q, cx, chao = Quadro(), 24, 61
    assento = chao - 16
    cad = (62, 66, 86)
    if v == COSTAS:
        pass
    q.parte(ret(cx - 1, assento + 2, cx + 2, chao - 2), (120, 124, 136), 1)
    q.parte(ret(cx - 8, chao - 3, cx + 9, chao), (52, 54, 64), 1)
    if v == LADO:
        q.parte(ret(cx - 11, assento - 16, cx - 7, assento + 1), cad, 1)
        q.parte(membro((cx - 3, assento - 1), (cx + 8, assento - 1), 4, 3.6) | membro((cx + 8, assento), (cx + 9, chao - 4), 3.4, 2.8), g["calca"])
        q.parte(elipse(cx + 11, chao - 3, 4.4, 2.6), (58, 40, 40), 1)
    else:
        for l in (-1, 1):
            q.parte(membro((cx + l * 5, assento), (cx + l * 6, chao - 5), 3.8, 3), g["calca"])
            q.parte(elipse(cx + l * 6, chao - 3, 4, 2.8), (58, 40, 40), 1)
    q.parte(ret(cx - 9, assento - 1, cx + 9, assento + 3), cad, 1)
    y = assento - 19
    q.parte(elipse(cx - (2 if v == LADO else 0), y + 10, g.get("largura", 8) + (0 if v == LADO else 1), 10), g["roupa"], 3)
    if v == FRENTE and g.get("gravata"):
        q.parte(poli([(cx - 2, y + 3), (cx + 2, y + 3), (cx + 2, y + 13), (cx - 2, y + 13)]), g["gravata"], 1)
    for l in ((1,) if v == LADO else (-1, 1)):
        d = (n if l > 0 else 1 - n) * 2
        if v == LADO:
            q.parte(membro((cx - 1, y + 6), (cx + 11, y + 12 - d), 3.2, 2.6), g["roupa"])
            q.parte(elipse(cx + 13, y + 12 - d, 2.6, 2.4), g["pele"], 1)
        else:
            q.parte(membro((cx + l * 8, y + 6), (cx + l * 8, y + 14 - d), 3.2, 2.8), g["roupa"])
            if v == FRENTE:
                q.parte(elipse(cx + l * 6, y + 15 - d, 2.6, 2.4), g["pele"], 1)
    cabeca(q, v, cx, y - 6 + n, g)
    if v == COSTAS:
        q.parte(ret(cx - 8, assento - 16, cx + 8, assento - 1), cad)
    return q


CLARA, MEDIA, ESCURA, PARDA = (240, 188, 150), (206, 146, 106), (128, 82, 60), (176, 118, 82)
JOGADOR = dict(pele=CLARA, roupa=(98, 150, 196), calca=(66, 62, 88), cabelo="topete", cor_cabelo=(92, 54, 40), cracha=True, mochila=(196, 92, 60))
CHEFE = dict(pele=(236, 172, 140), roupa=(58, 56, 82), calca=(48, 46, 68), cabelo="careca", cor_cabelo=(86, 74, 80), gravata=(204, 44, 48),
             bigode=(70, 48, 44), barriga=5, largura=9, paleto=True, cabeca=(9.5, 9.5), sapato=(32, 26, 34))
NPCS = [
    dict(pele=PARDA, roupa=(232, 226, 214), calca=(84, 70, 110), cabelo="coque", cor_cabelo=(120, 116, 124), lenco=(214, 90, 96), avental=(96, 170, 156), barriga=2),
    dict(pele=ESCURA, roupa=(62, 84, 120), calca=(40, 44, 60), cabelo="curto", cor_cabelo=(36, 30, 36), bone=(40, 56, 90), bigode=(40, 32, 36), largura=9, gravata=(30, 34, 48)),
    dict(pele=CLARA, roupa=(78, 66, 96), calca=(60, 74, 96), cabelo="longo", cor_cabelo=(196, 84, 130), oculos=True, cracha=True, largura=7),
    dict(pele=MEDIA, roupa=(232, 168, 84), calca=(108, 92, 76), cabelo="topete", cor_cabelo=(52, 36, 36), cracha=True),
    dict(pele=CLARA, roupa=(120, 142, 100), calca=(86, 66, 60), cabelo="coque", cor_cabelo=(196, 188, 184), oculos=True, largura=7),
    dict(pele=ESCURA, roupa=(176, 52, 62), calca=(44, 42, 56), cabelo="curto", cor_cabelo=(34, 28, 34), bone=(176, 52, 62), largura=8),
    dict(pele=MEDIA, roupa=(150, 164, 178), calca=(76, 70, 82), cabelo="careca", cor_cabelo=(70, 54, 50), oculos=True, gravata=(70, 120, 90), barriga=2),
]
PASSOS = [i / 6 for i in range(6)]


def folha(nome, linhas):
    img = nova(L * 3, A * len(linhas))
    for i, fazer in enumerate(linhas):
        for v in (FRENTE, LADO, COSTAS):
            fazer(v).colar(img, v * L, i * A)
    salvar(img, nome)


def linhas_base(g):
    return ([lambda v: corpo_em_pe(g, v), lambda v: corpo_em_pe(g, v, sobe=1)]
            + [lambda v, p=p: corpo_em_pe(g, v, p) for p in PASSOS])


def fazer_jogador():
    folha("jogador", linhas_base(JOGADOR) + [lambda v, p=p: corpo_em_pe(JOGADOR, v, p, corre=True) for p in PASSOS]
          + [lambda v, n=n: dormindo(JOGADOR, v, n) for n in (0, 1)] + [lambda v, n=n: sentado(JOGADOR, v, n) for n in (0, 1)])


def fazer_chefe():
    folha("chefe", linhas_base(CHEFE) + [lambda v, p=p: corpo_em_pe(CHEFE, v, p, "bravo", corre=True) for p in PASSOS]
          + [lambda v, n=n: corpo_em_pe(CHEFE, v, None, "grita", sobe=n, braco="alto") for n in (0, 1)])


def fazer_pessoas():
    for i, g in enumerate(NPCS):
        folha(f"npc{i}", linhas_base(g))
    folha("sentados", [lambda v, g=g, n=n: sentado(g, v, n) for g in NPCS for n in (0, 1)])


# ---------- ícones 24x24 ----------
def fazer_icones():
    des = []
    def icone(f):
        des.append(f)
    @icone
    def cafe(q):
        q.parte(poli([(5, 6), (19, 6), (21, 22), (3, 22)]), (150, 92, 56), 3)
        q.parte(ret(5, 3, 19, 7), (196, 140, 90), 1)
        q.parte(elipse(12, 14, 4, 4.5), (60, 34, 28), 1)
        q.pontos({(12 + (i % 3 == 0), 11 + i) for i in range(7)}, (196, 140, 90))
    @icone
    def cracha(q):
        q.parte(ret(10, 1, 14, 7), (70, 120, 200), 1)
        q.parte(ret(4, 6, 20, 22), BRANCO)
        q.parte(elipse(12, 12, 3, 3), CLARA, 1)
        q.pontos(ret(7, 17, 17, 18) | ret(7, 19, 14, 20), (70, 120, 200))
    @icone
    def pendrive(q):
        q.parte(ret(8, 9, 16, 22), (60, 180, 130))
        q.parte(ret(9, 3, 15, 9), (190, 196, 206), 1)
        q.pontos({(11, 5), (13, 5)}, PRETO)
    @icone
    def travesseiro(q):
        q.parte(elipse(12, 13, 10, 6) | ret(3, 8, 21, 18), (226, 232, 246), 3)
        q.pontos({(x, 13) for x in range(6, 18, 2)}, (120, 160, 220))
    @icone
    def mascara(q):
        q.pontos(ret(1, 9, 23, 11), (60, 50, 90))
        q.parte(elipse(7, 13, 6, 5) | elipse(17, 13, 6, 5) | ret(7, 8, 17, 14), (120, 90, 190), 2)
        for x in (4, 14):
            q.pontos({(x, 13), (x + 1, 14), (x + 2, 14), (x + 3, 14), (x + 4, 13)}, BRANCO)
    @icone
    def tampao(q):
        for x, y in ((7, 12), (16, 14)):
            q.parte(membro((x, y - 5), (x, y + 5), 3, 4), (250, 150, 70), 2)
    @icone
    def livro(q):
        q.parte(poli([(4, 4), (18, 2), (20, 19), (6, 22)]), (180, 60, 60), 3)
        q.parte(poli([(6, 20), (20, 17), (20, 20), (6, 23)]), BRANCO, 1)
        q.pontos(ret(9, 7, 15, 9), (240, 200, 90))
    @icone
    def rolo(q):
        q.parte(elipse(12, 12, 10, 10), (130, 134, 150), 3)
        for a in range(5):
            q.parte(elipse(12 + math.cos(a * 1.257) * 5.6, 12 + math.sin(a * 1.257) * 5.6, 2.2, 2.2), (44, 40, 56), 1)
        q.parte(elipse(12, 12, 1.6, 1.6), (44, 40, 56), 1)
    @icone
    def pipoca(q):
        q.parte(poli([(5, 9), (19, 9), (17, 22), (7, 22)]), (240, 236, 226), 2)
        for x in (7, 11, 15):
            q.pontos(ret(x, 10, x + 2, 22), (210, 50, 54))
        for x, y in ((6, 7), (10, 5), (14, 5), (18, 7), (12, 8)):
            q.parte(elipse(x, y, 2.8, 2.6), (252, 232, 150), 1)
    @icone
    def oculos3d(q):
        q.parte(ret(2, 8, 22, 17), BRANCO, 1)
        q.parte(ret(4, 10, 10, 15), (220, 50, 60), 1)
        q.parte(ret(14, 10, 20, 15), (50, 130, 230), 1)
    img = nova(24 * len(des), 24)
    for i, f in enumerate(des):
        q = Quadro(24, 24)
        f(q)
        q.colar(img, i * 24, 0)
    salvar(img, "icones")


# ---------- texturas 64x64 em uma tira ----------
def fazer_texturas():
    N, r = 64, random.Random(4)
    ruido_base = [[r.random() for _ in range(N)] for _ in range(N)]
    def suave(x, y, passo):
        gx, gy = x / passo, y / passo
        n = N // passo
        x0, y0, fx, fy = int(gx), int(gy), gx % 1, gy % 1
        b = lambda i, j: ruido_base[(j % n) * 3 % N][(i % n) * 5 % N]
        return ((b(x0, y0) * (1 - fx) + b(x0 + 1, y0) * fx) * (1 - fy)
                + (b(x0, y0 + 1) * (1 - fx) + b(x0 + 1, y0 + 1) * fx) * fy)
    def pix(x, y):
        return ruido_base[y % N][x % N]
    def liso(x, y): return .9 + .1 * pix(x, y)
    def piso(x, y):
        if x % 32 == 0 or y % 32 == 0: return .5
        if x % 32 == 1 or y % 32 == 1: return 1.0
        return .8 + .08 * pix(x, y) - .22 * max(0, suave(x, y, 16) - .55) + .05 * ((x // 32 + y // 32) % 2)
    def carpete(x, y): return .68 + .26 * pix(x, y) + .08 * ((x + y) % 2) - .12 * suave(x, y, 16)
    def madeira(x, y):
        t = y // 16
        if y % 16 == 0 or (x + t * 23) % 64 == 0: return .45
        return .78 + .14 * math.sin((y + suave(x, y, 16) * 9) * 1.7) + .1 * pix(x // 6, y)
    def concreto(x, y):
        return .76 + .14 * pix(x, y) - .24 * suave(x, y, 16) + (-.2 if abs(x - 20 - 8 * suave(0, y, 8)) < .6 and y > 24 else 0)
    def metal(x, y):
        if x % 32 in (0, 31): return .55
        return .86 + .12 * pix(3, y) + (.1 if (x % 32, y % 16) in ((4, 4), (27, 4)) else 0)
    def tecido(x, y): return .78 + .14 * ((x // 2 + y // 2) % 2) + .08 * pix(x, y)
    def parede(x, y):          # y = 0 fica no alto; manchas escorrendo e rodapé
        m = max(0, suave(x, 0, 8) - .5) * max(0, 1 - y / 46)
        return .9 + .07 * pix(x, y) - m * .9 - .16 * max(0, suave(x, y, 16) - .5)
    def grama(x, y): return .55 + .45 * pix(x, y // 2) * (.6 + .5 * suave(x, y, 8))
    def pedra(x, y):
        l = y // 16
        dx = (x + (l % 2) * 16) % 32
        if y % 16 == 0 or dx == 0: return .48
        if y % 16 == 1 or dx == 1: return 1.0
        return .76 + .14 * pix(x, y) + .1 * pix(((x + (l % 2) * 16) // 32) * 7, l * 5)
    def asfalto(x, y): return .7 + .3 * pix(x, y) - .2 * suave(x, y, 16)
    def folha(x, y): return .45 + .55 * pix(x // 2 + (y // 3) * 7, y // 2)
    def teto(x, y):
        if x % 32 == 0 or y % 32 == 0: return .55
        return .84 + .05 * pix(x, y) - (.22 if pix(x, y) > .86 else 0) - .25 * max(0, suave(x + 9, y, 16) - .62) * 2
    def azulejo(x, y):
        if x % 8 == 0 or y % 8 == 0: return .6
        if x % 8 == 1 and y % 8 < 5: return 1.0
        return .84 + .08 * pix(x // 8, y // 8) - .2 * max(0, suave(x, y, 16) - .6)
    def janela(x, y):
        if 4 <= x % 16 < 13 and 4 <= y % 16 < 13:
            return -1 if pix(x // 16 * 3, y // 16 * 11) > .72 else .3 + .1 * pix(x // 16, y // 16)
        return .8 + .1 * pix(x, y)
    def tela(x, y):
        linha = y // 4
        fim = 8 + int(pix(linha * 3, 9) * 48)
        ini = int(pix(linha * 5, 2) * 3) * 4 + 4
        return 1.0 if y % 4 in (1, 2) and ini <= x < fim and (x // 3 + linha) % 5 else .42
    fs = [liso, piso, carpete, madeira, concreto, metal, tecido, parede, grama, pedra, asfalto, folha, teto, azulejo, janela, tela]
    img = nova(N, N * len(fs))
    for i, f in enumerate(fs):
        for y in range(N):
            for x in range(N):
                c = f(x, y)
                k = int(max(0, min(1, c)) * 15) * 17          # poucos tons, como em jogos antigos
                img.set_at((x, i * N + y), (255, 226, 150, 100) if c < 0 else (k, k, k, 255))
    salvar(img, "texturas")

    img = nova(64, 64)          # água: riscos claros caindo
    for x in range(64):
        forca, fase = .3 + .7 * pix(x // 2, 7), pix(x // 2, 21) * 6.28
        for y in range(64):
            o = .5 + .5 * math.sin(2 * math.pi * y / 32 + fase)
            a = forca * (.35 + .65 * o)
            img.set_at((x, y), (150 + int(100 * o), 200 + int(50 * o), 255, int(int(a * 5) / 5 * 255)))
    salvar(img, "agua")


TAREFAS = {"jogador": fazer_jogador, "chefe": fazer_chefe, "pessoas": fazer_pessoas, "icones": fazer_icones, "texturas": fazer_texturas}
if __name__ == "__main__":
    for nome in sys.argv[1:] or TAREFAS:
        TAREFAS[nome]()
        print("ok:", nome)
