"""Bonecos articulados que andam: o chefe e os pedestres do jardim."""
import math

from malha import Malha

PRETO = (34, 32, 38)


class Boneco:
    """Corpo com braços e pernas que balançam conforme a velocidade."""

    def __init__(self, pai, pele, roupa, calca, cabelo=None, barriga=1.0):
        self.no = pai.attachNewNode("boneco")
        self.passo = 0.0
        corpo = Malha()
        corpo.esfera(0, 0, 1.12, 0.27 * barriga, 0.2 * barriga, 0.38, roupa, 12)
        corpo.caixa(-0.17, -0.11, 0.74, 0.17, 0.11, 0.9, calca)
        sombra = [(math.cos(i * math.pi / 6) * 0.42, math.sin(i * math.pi / 6) * 0.42) for i in range(13)]
        for a, b in zip(sombra, sombra[1:]):
            corpo.quad((0, 0, 0.02), (*a, 0.02), (*b, 0.02), (0, 0, 0.02), (60, 60, 60, 90), brilho=True)
        self.enfeitar_corpo(corpo)
        corpo.criar_no(self.no).setTransparency(True)

        self.cabeca = self.no.attachNewNode("cabeca")
        self.cabeca.setZ(1.62)
        cabeca = Malha()
        cabeca.esfera(0, 0, 0, 0.17, 0.18, 0.2, pele, 12)
        for lado in (-1, 1):
            cabeca.esfera(lado * 0.07, 0.155, 0.03, 0.042, 0.03, 0.045, (250, 250, 250), 8)
            cabeca.esfera(lado * 0.07, 0.18, 0.03, 0.018, 0.015, 0.022, PRETO, 6)
            cabeca.esfera(lado * 0.17, 0, 0, 0.035, 0.04, 0.05, pele, 6)
        if cabelo:
            cabeca.esfera(0, -0.03, 0.06, 0.185, 0.185, 0.17, cabelo, 10)
        self.enfeitar_cabeca(cabeca)
        cabeca.criar_no(self.cabeca)

        self.membros = []
        for lado in (-1, 1):
            braco = Malha()
            braco.caixa(-0.055, -0.06, -0.5, 0.055, 0.06, 0.04, roupa)
            braco.esfera(0, 0, -0.55, 0.065, 0.065, 0.07, pele, 6)
            no = braco.criar_no(self.no)
            no.setPos(lado * 0.29 * barriga, 0, 1.36)
            perna = Malha()
            perna.caixa(-0.075, -0.085, -0.72, 0.075, 0.085, 0.06, calca)
            perna.caixa(-0.08, -0.09, -0.78, 0.08, 0.17, -0.68, PRETO)
            no2 = perna.criar_no(self.no)
            no2.setPos(lado * 0.1, 0, 0.78)
            self.membros.append((no, no2, lado))

    def enfeitar_corpo(self, malha):
        pass

    def enfeitar_cabeca(self, malha):
        pass

    def animar(self, dt, velocidade):
        self.passo += velocidade * dt * 3.2
        angulo = math.sin(self.passo) * min(42, velocidade * 11)
        for braco, perna, lado in self.membros:
            braco.setP(angulo * lado)
            perna.setP(-angulo * lado)


class BonecoChefe(Boneco):
    def __init__(self, pai):
        super().__init__(pai, (232, 160, 135), (58, 62, 88), (44, 46, 62), barriga=1.35)
        self.no.setScale(1.08)

    def enfeitar_corpo(self, g):
        g.quad((-0.12, 0.27, 1.38), (0.12, 0.27, 1.38), (0.02, 0.3, 1.0), (-0.02, 0.3, 1.0), (250, 248, 240))
        g.quad((0.12, 0.27, 1.38), (-0.12, 0.27, 1.38), (-0.02, 0.3, 1.0), (0.02, 0.3, 1.0), (250, 248, 240))
        g.caixa(-0.035, 0.27, 0.95, 0.035, 0.32, 1.4, (204, 40, 46))

    def enfeitar_cabeca(self, g):
        g.esfera(0, 0.17, -0.05, 0.1, 0.04, 0.03, (84, 56, 46), 8)            # bigode
        g.esfera(0, 0.19, -0.01, 0.035, 0.04, 0.035, (222, 140, 116), 6)      # nariz
        for lado in (-1, 1):
            g.esfera(lado * 0.155, -0.04, 0, 0.05, 0.1, 0.07, (92, 84, 82), 6)
            x0, x1 = lado * 0.025, lado * 0.12
            z0, z1 = 0.075, 0.115                                             # sobrancelha brava
            g.caixa(x0, 0.16, z0, (x0 + x1) / 2, 0.2, z0 + 0.03, PRETO)
            g.caixa((x0 + x1) / 2, 0.16, z1 - 0.02, x1, 0.19, z1 + 0.01, PRETO)

    def bravo(self, sim, t):
        if sim:
            self.cabeca.setColorScale(1, 0.5, 0.45, 1)
            self.cabeca.setPos(math.sin(t * 60) * 0.012, 0, 1.62)
        else:
            self.cabeca.clearColorScale()
            self.cabeca.setPos(0, 0, 1.62)


class Pedestre:
    """Alguém dando voltas pelo jardim, só para dar vida ao lugar."""

    def __init__(self, boneco, rota, velocidade):
        self.boneco, self.rota, self.velocidade = boneco, rota, velocidade
        self.alvo = 1
        boneco.no.setPos(*rota[0], 0.04)

    def atualizar(self, dt):
        no = self.boneco.no
        x, y = no.getX(), no.getY()
        tx, ty = self.rota[self.alvo]
        d = math.hypot(tx - x, ty - y)
        if d < 0.2:
            self.alvo = (self.alvo + 1) % len(self.rota)
            return
        passo = min(d, self.velocidade * dt)
        no.setPos(x + (tx - x) / d * passo, y + (ty - y) / d * passo, 0.04)
        no.setH(math.degrees(math.atan2(-(tx - x), ty - y)))
        self.boneco.animar(dt, self.velocidade)
