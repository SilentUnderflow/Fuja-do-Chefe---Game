"""Área externa: jardim, rotatória com chafariz, rua, céu e cidade ao fundo."""
import math
import random

from panda3d.core import (Geom, GeomNode, GeomTriangles, GeomVertexData, GeomVertexFormat,
                          GeomVertexWriter, NodePath, PNMImage, SamplerState, Texture,
                          TransparencyAttrib)

import moveis as m
from malha import Malha
from mundo import LIMITE_X, LIMITE_Y
from predio import Soneca, placa

GRAMA = (112, 168, 84)
CALCADA = (208, 200, 184)
ASFALTO = (78, 80, 88)
FAIXA = (240, 238, 228)
PEDRA = (196, 190, 178)
RAIO_CARRO = 8.75


class Fita:
    """Superfície com textura de água que desliza para parecer que cai."""

    def __init__(self):
        self.dados = GeomVertexData("agua", GeomVertexFormat.getV3t2(), Geom.UHStatic)
        self.pos = GeomVertexWriter(self.dados, "vertex")
        self.uv = GeomVertexWriter(self.dados, "texcoord")
        self.tris = GeomTriangles(Geom.UHStatic)
        self.n = 0

    def faixa(self, esquerda, direita, repetir_u=1.0, repetir_v=1.0):
        for i, (a, b) in enumerate(zip(esquerda, direita)):
            v = -i / (len(esquerda) - 1) * repetir_v
            for p, u in ((a, 0), (b, repetir_u)):
                self.pos.addData3(*p)
                self.uv.addData2(u, v)
            if i:
                k = self.n
                self.tris.addVertices(k - 2, k - 1, k)
                self.tris.addVertices(k - 1, k + 1, k)
            self.n += 2

    def cortina(self, cx, cy, z0, z1, r0, r1, lados=20):
        for i in range(lados):
            a, b = 2 * math.pi * i / lados, 2 * math.pi * (i + 1) / lados
            linha = []
            for ang in (a, b):
                pontos = []
                for k in range(5):
                    f = k / 4      # a água abre um pouco e cai em curva
                    r = r1 + (r0 - r1) * math.sqrt(f)
                    pontos.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r, z1 + (z0 - z1) * f))
                linha.append(pontos)
            self.faixa(*linha, repetir_u=0.5, repetir_v=(z1 - z0) * 0.7)

    def jato(self, ang, r0, r1, z0, altura, largura=0.09):
        lado = (-math.sin(ang) * largura, math.cos(ang) * largura)
        esq, dir_ = [], []
        for k in range(11):
            f = k / 10
            r = r0 + (r1 - r0) * f
            z = z0 + 4 * altura * f * (1 - f)
            x, y = math.cos(ang) * r, math.sin(ang) * r
            esq.append((x - lado[0], y - lado[1], z))
            dir_.append((x + lado[0], y + lado[1], z))
        self.faixa(esq, dir_, 0.3, 2.0)

    def criar_no(self, pai, textura, cor):
        geom = Geom(self.dados)
        geom.addPrimitive(self.tris)
        no = GeomNode("agua")
        no.addGeom(geom)
        caminho = NodePath(no)
        caminho.reparentTo(pai)
        caminho.setTexture(textura)
        caminho.setColor(*cor)
        caminho.setTwoSided(True)
        caminho.setTransparency(TransparencyAttrib.MAlpha)
        caminho.setDepthWrite(False)
        caminho.setBin("transparent", 20)
        return caminho


def textura_agua():
    sorteio = random.Random(3)
    img = PNMImage(64, 64, 4)
    for x in range(64):
        forca, fase = sorteio.uniform(0.35, 0.95), sorteio.uniform(0, 6.28)
        for y in range(64):
            onda = 0.5 + 0.5 * math.sin(2 * math.pi * y / 64 * 2 + fase)
            img.setXel(x, y, 0.78 + 0.22 * onda)
            img.setAlpha(x, y, forca * (0.45 + 0.55 * onda))
    tex = Texture("agua")
    tex.load(img)
    tex.setWrapU(SamplerState.WM_repeat)
    tex.setWrapV(SamplerState.WM_repeat)
    tex.setMinfilter(SamplerState.FT_linear_mipmap_linear)
    return tex


class Jardim:
    def __init__(self, pai, mundo, fonte, sonecas):
        self.no = pai.attachNewNode("jardim")
        self.mundo, self.fonte, self.sonecas = mundo, fonte, sonecas
        self.malha = Malha()
        self.sorteio = random.Random(7)
        self._chao()
        self._chafariz()
        self._plantas()
        self._bancos_e_postes()
        self._portaria()
        self.malha.criar_no(self.no, "jardim")
        self._ceu(pai)
        self.carro = self._carro()
        self.angulo_carro, self.velocidade_carro = 0.0, 0.0

    # As peças do módulo moveis funcionam aqui com estas quatro funções.
    def caixa(self, x0, y0, z0, x1, y1, z1, cor, solido=True, opaco=True, brilho=False):
        self.malha.caixa(x0, y0, z0, x1, y1, z1, cor, brilho)
        if solido:
            self.mundo.solido(x0, y0, z0, x1, y1, z1, opaco)

    def cilindro(self, x, y, z0, z1, r0, r1, cor, lados=8):
        self.malha.cilindro(x, y, z0, z1, r0, r1, cor, lados)

    def esfera(self, x, y, z, r, cor, rz):
        self.malha.esfera(x, y, z, r, r, rz, cor, 8)

    def bloqueio(self, x0, y0, z0, x1, y1, z1):
        self.mundo.solido(x0, y0, z0, x1, y1, z1)

    def _chao(self):
        g = self.malha
        for i in range(-14, 14):          # grama em quadros com tons diferentes
            for j in range(-10, 10):
                t = self.sorteio.uniform(0.95, 1.05)
                g.piso(i * 4, j * 4, i * 4 + 4, j * 4 + 4, 0, tuple(int(c * t) for c in GRAMA))
        for lado in (-1, 1):
            g.piso(lado * 10, -2.2, lado * 20, 2.2, 0.015, CALCADA)          # até as torres
            g.piso(lado * 17.6, -16, lado * 20, 16, 0.02, CALCADA)           # ao longo da fachada
            g.piso(lado * 4, -33, lado * 5.8, -10, 0.015, CALCADA)           # ao lado da rua
        g.piso(-1.5, 10, 1.5, 21, 0.015, CALCADA)
        g.anel(0, 25, 0, 6, 0.02, CALCADA, 32)                               # pracinha
        g.anel(0, 0, 11, 13, 0.03, CALCADA)
        g.piso(-4, -60, 4, -9, 0.035, ASFALTO)
        g.anel(0, 0, 6, 11, 0.045, ASFALTO)
        g.piso(-140, -52, 140, -42, 0.04, ASFALTO)                           # avenida lá fora
        g.piso(-140, -42, 140, -34.5, -0.02, CALCADA)
        for i in range(-34, 34):
            g.piso(i * 4, -47.1, i * 4 + 2, -46.9, 0.06, FAIXA)
        for i in range(20):                                                 # tracejado da rotatória
            a = 2 * math.pi * i / 20
            x, y = math.cos(a) * 8.7, math.sin(a) * 8.7
            tx, ty, rx, ry = -math.sin(a) * .5, math.cos(a) * .5, math.cos(a) * .07, math.sin(a) * .07
            g.quad((x + rx - tx, y + ry - ty, .06), (x + rx + tx, y + ry + ty, .06),
                   (x - rx + tx, y - ry + ty, .06), (x - rx - tx, y - ry - ty, .06), FAIXA)
        for i in range(6):
            g.piso(-0.08, -14 - i * 3.4, 0.08, -12.4 - i * 3.4, 0.055, FAIXA)
        for lado in (-1, 1):                                                # faixas de pedestre
            for i in range(5):
                g.piso(lado * 6.3, -1.9 + i * 0.8, lado * 10.7, -1.5 + i * 0.8, 0.065, FAIXA)
        for i in range(5):
            g.piso(-1.9 + i * 0.8, 6.3, -1.5 + i * 0.8, 10.7, 0.065, FAIXA)

    def _chafariz(self):
        g, mundo = self.malha, self.mundo
        g.cilindro(0, 0, 0, 0.14, 6, 6, (222, 216, 202), 40)                 # ilha
        mundo.solido_redondo(0, 0, 6, 0, 0.14, 13)
        g.anel(0, 0, 5.2, 5.85, 0.16, (96, 156, 78), 40)
        for i in range(56):
            a = 2 * math.pi * i / 56
            if min(abs(math.sin(a)), abs(math.cos(a))) < 0.16:
                continue
            cor = ((236, 90, 110), (250, 206, 80), (240, 240, 250), (170, 110, 210))[i % 4]
            x, y = math.cos(a) * 5.5, math.sin(a) * 5.5
            g.cilindro(x, y, 0.15, 0.36, 0.02, 0.02, (70, 130, 60), 4)
            g.esfera(x, y, 0.4, 0.1, 0.1, 0.08, cor, 6)
        g.cilindro(0, 0, 0.14, 0.7, 4.1, 4.0, PEDRA, 32, topo=False)
        g.anel(0, 0, 3.6, 4.06, 0.7, (224, 218, 206), 32)
        g.anel(0, 0, 0, 3.62, 0.52, (74, 158, 200), 32)
        mundo.solido_redondo(0, 0, 4.0, 0, 0.7, 15)
        for z0, z1, r0, r1 in ((0.5, 1.9, 0.6, 0.35), (1.7, 2.1, 0.4, 2.1), (2.1, 3.1, 0.3, 0.22),
                               (3.0, 3.3, 0.25, 1.2), (3.3, 4.1, 0.18, 0.1)):
            g.cilindro(0, 0, z0, z1, r0, r1, PEDRA, 20)
        g.anel(0, 0, 0, 2.0, 2.12, (110, 186, 220), 20)
        g.anel(0, 0, 0, 1.12, 3.32, (110, 186, 220), 20)
        g.esfera(0, 0, 4.2, 0.24, 0.24, 0.24, (226, 186, 90))
        mundo.solido_redondo(0, 0, 0.9, 0, 4.2, 4)

        self.tex_agua = textura_agua()
        queda = Fita()
        queda.cortina(0, 0, 0.54, 2.12, 2.45, 2.1)
        queda.cortina(0, 0, 2.14, 3.32, 1.5, 1.2)
        for i in range(12):
            queda.jato(2 * math.pi * i / 12, 3.5, 1.7, 0.6, 2.2)
        for i in range(6):
            queda.jato(2 * math.pi * i / 6, 0.05, 0.8, 4.3, 0.7, 0.06)
        self.agua = queda.criar_no(self.no, self.tex_agua, (0.86, 0.95, 1, 0.9))
        espuma = Malha()
        espuma.anel(0, 0, 2.3, 2.75, 0.55, (240, 250, 255, 170), 24)
        espuma.anel(0, 0, 1.4, 1.7, 2.14, (240, 250, 255, 170), 20)
        self.espuma = espuma.criar_no(self.no, "espuma")
        self.espuma.setTransparency(TransparencyAttrib.MAlpha)
        self.sonecas.append(Soneca("Beirada do chafariz", 0, -4.7, 0.14, 3))

    def _arvore(self, x, y, porte=1.0):
        g, s = self.malha, self.sorteio
        g.cilindro(x, y, 0, 2.2 * porte, 0.22 * porte, 0.14 * porte, (118, 82, 56), 7)
        tom = s.randint(-14, 14)
        for dx, dy, z, r in ((0, 0, 3.3, 1.35), (0.8, 0.3, 2.8, 0.95), (-0.7, 0.5, 2.9, 1.0),
                             (0.1, -0.8, 2.7, 0.95)):
            g.esfera(x + dx * porte, y + dy * porte, z * porte, r * porte, r * porte, r * porte * 0.9,
                     (72 + tom, 142 + tom, 70), 8)
        self.mundo.solido(x - 0.2, y - 0.2, 0, x + 0.2, y + 0.2, 2.2)

    def _cerca_viva(self, x0, y0, x1, y1, h=1.1, cor=(66, 128, 66)):
        self.caixa(x0, y0, 0, x1, y1, h, cor)

    def _plantas(self):
        for lado in (-1, 1):
            for x, y, p in ((15, 6, 1.1), (15, -6, 1.1), (13, 13, 1.3), (14.5, 21, 1.2), (9, 29, 1.2),
                            (8.8, 17, 1), (13, -14, 1.3), (9.5, -20, 1.1), (14.5, -26, 1.2),
                            (25, 20, 1.4), (33, 24, 1.2), (42, 20, 1.4), (47, 28, 1.1), (28, 29, 1.1),
                            (25, -20, 1.4), (34, -25, 1.2), (43, -20, 1.4), (48, 0, 1)):
                self._arvore(lado * x, y, p)
            self._cerca_viva(lado * 7.5, 21.5, lado * 8.1, 27)
            self._cerca_viva(lado * 6.6, -31, lado * 7.2, -14.5, 0.8)
            self._cerca_viva(lado * 50.4, -33, lado * 51.4, 33, 2.4)
            self._cerca_viva(lado * 4.4, -33.4, lado * 51.4, -32.4, 2.4)
        self._cerca_viva(-51.4, 32.4, 51.4, 33.4, 2.4)
        s, g = self.sorteio, self.malha
        for _ in range(420):              # tufos de grama e florzinhas
            x, y = s.uniform(-49, 49), s.uniform(-31, 31)
            r = math.hypot(x, y)
            if r < 13.5 or abs(x) < 7.5 or math.hypot(x, y - 25) < 7 or (17 < abs(x) and abs(y) < 17):
                continue
            if abs(x) < 20 and abs(y) < 2.6:
                continue
            if s.random() < 0.6:
                g.cilindro(x, y, 0, s.uniform(0.15, 0.35), 0.09, 0, (92, 150, 70), 4)
            else:
                g.cilindro(x, y, 0, 0.2, 0.015, 0.015, (80, 140, 64), 3)
                g.esfera(x, y, 0.22, 0.07, 0.07, 0.05, s.choice(m.ROUPAS), 5)

    def _banco(self, x, y, giro):
        p = m.Peca(self, x, y, giro)
        for i in range(3):
            p.caixa(-0.9, -0.2 + i * 0.16, 0.42, 0.9, -0.08 + i * 0.16, 0.47, m.MADEIRA)
        for h in (0.6, 0.78):
            p.caixa(-0.9, -0.28, h, 0.9, -0.23, h + 0.13, m.MADEIRA)
        for a in (-0.8, 0.72):
            p.caixa(a, -0.28, 0, a + 0.08, 0.26, 0.42, m.GRAFITE)
            p.caixa(a, -0.3, 0.4, a + 0.08, -0.27, 0.9, m.GRAFITE)
        p.bloqueio(-0.9, -0.3, 0.9, 0.28, 0.6)

    def _bancos_e_postes(self):
        for x, y, giro in ((-4.6, 25, 3), (4.6, 25, 1), (0, 29.6, 2), (-14.8, 3.4, 2), (14.8, 3.4, 2),
                           (-14.8, -3.4, 0), (14.8, -3.4, 0)):
            self._banco(x, y, giro)
        g = self.malha
        for x, y in ((-12.6, 4.5), (12.6, 4.5), (-12.6, -4.5), (12.6, -4.5), (2.4, 19), (-2.4, 19),
                     (6.3, -16), (-6.3, -16), (6.3, -28), (-6.3, -28)):
            g.cilindro(x, y, 0, 3.4, 0.07, 0.05, m.GRAFITE, 6)
            g.esfera(x, y, 3.55, 0.2, 0.2, 0.2, (255, 246, 214))
            self.mundo.solido(x - 0.1, y - 0.1, 0, x + 0.1, y + 0.1, 3.4)
        # Árvore central da pracinha
        self._arvore(0, 25, 1.5)
        g.cilindro(0, 25, 0, 0.45, 1.1, 1.1, PEDRA, 16)
        self.mundo.solido_redondo(0, 25, 1.1, 0, 0.45, 5)
        self.sonecas.append(Soneca("Banco da pracinha", 0, 28.7, 0, 2))

    def _portaria(self):
        self.caixa(4.6, -31.8, 0, 6.4, -29.6, 2.5, (222, 214, 198))
        self.caixa(4.4, -32, 2.5, 6.6, -29.4, 2.7, (150, 70, 60), solido=False)
        self.caixa(4.55, -31.4, 1.1, 4.6, -30, 2.0, (150, 200, 220), solido=False, brilho=True)
        for i in range(9):                # cancela
            self.caixa(-4.4 + i, -32.6, 0.95, -3.4 + i, -32.5, 1.1,
                       (220, 60, 50) if i % 2 else (246, 244, 238), solido=False)
        self.mundo.solido(-4.6, -33, 0, 4.6, -32.4, 2.4, opaco=False)
        for x in (-4.7, 4.7):
            self.caixa(x - 0.3, -33.2, 0, x + 0.3, -32.4, 4.6, PEDRA)
        self.caixa(-5, -33, 4.6, 5, -32.6, 5.7, (52, 58, 74), solido=False)
        for y, direcao in ((-33.03, 0), (-32.57, 180)):
            placa(self.no, self.fonte, "EDIFÍCIO COCHILO", 0, y, 4.95, direcao, 0.85, (1, 0.85, 0.4, 1))

    def _ceu(self, pai):
        ceu, s = Malha(), random.Random(11)
        baixo, alto = (214, 232, 242), (92, 156, 220)
        raio, n = 260, 24
        for i in range(34):
            a0, a1 = -0.1 + i * 0.05, -0.1 + (i + 1) * 0.05
            f = min(1, i / 22)
            cor = tuple(int(b + (a - b) * f) for a, b in zip(alto, baixo))
            for j in range(n):
                p, q = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
                def ponto(lat, lon):
                    return (raio * math.cos(lat) * math.cos(lon), raio * math.cos(lat) * math.sin(lon),
                            raio * math.sin(lat))
                ceu.quad(ponto(a0, q), ponto(a0, p), ponto(a1, p), ponto(a1, q), cor, brilho=True)
        ceu.esfera(90, -120, 150, 12, 12, 12, (255, 250, 210))
        no = ceu.criar_no(pai, "ceu")
        no.setFogOff()
        no.setBin("background", 0)
        no.setDepthWrite(False)

        nuvens = Malha()
        for _ in range(16):
            a, d, z = s.uniform(0, 6.28), s.uniform(90, 200), s.uniform(55, 95)
            for k in range(4):
                nuvens.esfera(math.cos(a) * d + k * 7 - 10, math.sin(a) * d + s.uniform(-3, 3), z,
                              s.uniform(6, 10), 6, s.uniform(2.5, 4), (255, 255, 255), 8)
        self.nuvens = nuvens.criar_no(pai, "nuvens")
        self.nuvens.setFogOff()

        cidade = Malha()
        cidade.piso(-200, -200, 200, 200, -0.06, (150, 170, 140))
        for _ in range(90):
            a, d = s.uniform(0, 6.28), s.uniform(82, 150)
            x, y = math.cos(a) * d, math.sin(a) * d
            w, l, h = s.uniform(5, 10), s.uniform(5, 10), s.uniform(8, 42)
            if y < 0 and abs(y + 47) < l + 8:
                continue
            tom = s.randint(130, 190)
            cidade.caixa(x - w, y - l, 0, x + w, y + l, h, (tom, tom + 6, tom + 18))
            for k in range(1, int(h / 4)):
                cidade.caixa(x - w - .1, y - l - .1, k * 4, x + w + .1, y + l + .1, k * 4 + 1.6,
                             (tom - 40, tom - 26, tom))
        cidade.criar_no(pai, "cidade")

    def _carro(self):
        g = Malha()
        amarelo = (250, 204, 60)
        g.caixa(-0.85, -2, 0.35, 0.85, 2, 0.95, amarelo)
        g.caixa(-0.75, -1.2, 0.95, 0.75, 0.8, 1.5, (70, 90, 110))
        g.caixa(-0.78, -1.2, 1.5, 0.78, 0.8, 1.58, amarelo)
        g.caixa(-0.3, -0.4, 1.58, 0.3, -0.1, 1.78, (250, 250, 240), brilho=True)
        for x in (-0.6, 0.3):
            g.caixa(x, 2, 0.6, x + 0.3, 2.03, 0.78, (255, 250, 210), brilho=True)
            g.caixa(x, -2.03, 0.6, x + 0.3, -2, 0.78, (230, 50, 40), brilho=True)
        for x in (-0.86, 0.86):
            for y in (-1.25, 1.25):
                g.esfera(x, y, 0.36, 0.12, 0.36, 0.36, (34, 34, 38), 10)
        return g.criar_no(self.no, "taxi")

    def atualizar(self, dt, t, jogador):
        self.agua.setTexOffset(self.agua.findTextureStage("*"), 0, t * 0.9)
        self.espuma.setH(t * 20)
        self.nuvens.setH(t * 0.25)
        # O táxi roda sem parar, mas freia se você estiver na frente.
        frente = self.angulo_carro + 0.55
        px, py = math.cos(frente) * RAIO_CARRO, math.sin(frente) * RAIO_CARRO
        livre = jogador.z > 2 or math.hypot(jogador.x - px, jogador.y - py) > 3.4
        alvo = 0.42 if livre else 0.0
        self.velocidade_carro += (alvo - self.velocidade_carro) * min(1, dt * (2 if livre else 9))
        self.angulo_carro = (self.angulo_carro + self.velocidade_carro * dt) % (2 * math.pi)
        a = self.angulo_carro
        self.carro.setPos(math.cos(a) * RAIO_CARRO, math.sin(a) * RAIO_CARRO, 0.04)
        self.carro.setH(math.degrees(a))

    def bate_no_carro(self, x, y, z):
        """True se o ponto estiver dentro da carroceria do táxi."""
        if z > 1.5:
            return False
        a = self.angulo_carro
        dx, dy = x - math.cos(a) * RAIO_CARRO, y - math.sin(a) * RAIO_CARRO
        lado, frente = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        return abs(lado) < 1.15 and abs(frente) < 2.3
