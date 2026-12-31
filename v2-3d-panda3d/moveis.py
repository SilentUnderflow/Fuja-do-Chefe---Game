"""Móveis e objetos dos andares.

Cada móvel é montado em medidas próprias: a = direita, b = frente, h = altura.
A classe Peca gira e posiciona o conjunto no andar.
"""
MADEIRA = (176, 120, 74)
MADEIRA_ESCURA = (112, 74, 48)
METAL = (150, 158, 168)
GRAFITE = (56, 60, 70)
BRANCO = (244, 242, 236)
VERDE = (72, 146, 82)
PELE = [(240, 194, 158), (198, 142, 104), (122, 80, 56), (226, 172, 132)]
ROUPAS = [(84, 142, 200), (196, 92, 88), (108, 160, 104), (214, 164, 72), (140, 104, 176)]
CABELOS = [(52, 36, 30), (32, 28, 30), (150, 98, 48), (96, 60, 40)]


class Peca:
    """Um lugar no andar com direção: giro em voltas de 90 graus."""

    def __init__(self, andar, u, v, giro=0):
        self.andar, self.u, self.v = andar, u, v
        self.c, self.s = ((1, 0), (0, 1), (-1, 0), (0, -1))[giro % 4]

    def ponto(self, a, b):
        return self.u + a * self.c - b * self.s, self.v + a * self.s + b * self.c

    def caixa(self, a0, b0, h0, a1, b1, h1, cor, solido=False, brilho=False):
        u0, v0 = self.ponto(a0, b0)
        u1, v1 = self.ponto(a1, b1)
        self.andar.caixa(u0, v0, h0, u1, v1, h1, cor, solido, brilho=brilho)

    def cilindro(self, a, b, h0, h1, r0, r1, cor, lados=8):
        u, v = self.ponto(a, b)
        self.andar.cilindro(u, v, h0, h1, r0, r1, cor, lados)

    def esfera(self, a, b, h, r, cor, rz=None):
        u, v = self.ponto(a, b)
        self.andar.esfera(u, v, h, r, cor, rz or r)

    def bloqueio(self, a0, b0, a1, b1, h1, h0=0.0):
        u0, v0 = self.ponto(a0, b0)
        u1, v1 = self.ponto(a1, b1)
        self.andar.bloqueio(u0, v0, h0, u1, v1, h1)


def pessoa_sentada(p, a, b, n, assento=0.48):
    """Colega trabalhando, virado para a frente (+b)."""
    pele, roupa, cabelo = PELE[n % 4], ROUPAS[n % 5], CABELOS[n % 4]
    p.caixa(a - 0.2, b - 0.12, assento, a + 0.2, b + 0.14, assento + 0.55, roupa)
    p.caixa(a - 0.18, b, assento, a + 0.18, b + 0.42, assento + 0.14, GRAFITE)
    p.caixa(a - 0.17, b + 0.3, 0, a + 0.17, b + 0.42, assento, GRAFITE)
    for lado in (-1, 1):
        p.caixa(a + lado * 0.2, b, assento + 0.3, a + lado * 0.29, b + 0.42, assento + 0.4, roupa)
        p.esfera(a + lado * 0.24, b + 0.45, assento + 0.35, 0.05, pele)
    p.esfera(a, b, assento + 0.74, 0.15, pele, 0.18)
    p.esfera(a, b - 0.03, assento + 0.81, 0.16, cabelo, 0.14)


def cadeira(p, a, b, cor=(66, 72, 90)):
    p.cilindro(a, b, 0, 0.05, 0.26, 0.2, GRAFITE, 6)
    p.cilindro(a, b, 0.05, 0.42, 0.03, 0.03, METAL, 6)
    p.caixa(a - 0.24, b - 0.22, 0.42, a + 0.24, b + 0.24, 0.5, cor)
    p.caixa(a - 0.22, b - 0.28, 0.55, a + 0.22, b - 0.2, 1.05, cor)


def estacao(p, n=0, ocupada=True, cor_divisoria=(120, 150, 170)):
    """Mesa com computador. Quem trabalha fica em b negativo, olhando para +b."""
    p.caixa(-0.8, -0.35, 0.7, 0.8, 0.35, 0.75, MADEIRA)
    p.caixa(-0.78, -0.33, 0, -0.72, 0.33, 0.7, METAL)
    p.caixa(0.4, -0.3, 0.05, 0.78, 0.33, 0.7, METAL)
    p.caixa(-0.85, 0.35, 0, 0.85, 0.41, 1.25, cor_divisoria)
    p.caixa(-0.08, 0.12, 0.75, 0.08, 0.24, 0.85, GRAFITE)
    p.caixa(-0.3, 0.14, 0.85, 0.3, 0.19, 1.2, GRAFITE)
    p.caixa(-0.27, 0.13, 0.88, 0.27, 0.14, 1.17, (120, 200, 236), brilho=True)
    p.caixa(-0.22, -0.2, 0.75, 0.22, -0.05, 0.77, BRANCO)
    p.caixa(0.45, -0.1, 0.75, 0.68, 0.2, 0.75 + 0.03 * (1 + n % 5), BRANCO)
    p.cilindro(-0.5, 0.05, 0.75, 0.85, 0.045, 0.045, ROUPAS[n % 5])
    p.bloqueio(-0.85, -0.35, 0.85, 0.41, 1.25)
    cadeira(p, 0, -0.75)
    if ocupada:
        pessoa_sentada(p, 0, -0.75, n)
        p.bloqueio(-0.3, -1.0, 0.3, -0.35, 1.3)


def sofa(p, cor=(186, 84, 76), largura=2.2):
    m = largura / 2
    p.caixa(-m, -0.42, 0.08, m, 0.42, 0.42, cor)
    p.caixa(-m, -0.42, 0.42, m, -0.18, 0.88, cor)
    for lado in (-1, 1):
        p.caixa(lado * m, -0.42, 0.08, lado * (m - 0.2), 0.42, 0.62, cor)
    claro = tuple(min(255, c + 22) for c in cor)
    p.caixa(-m + 0.22, -0.18, 0.42, -0.02, 0.4, 0.52, claro)
    p.caixa(0.02, -0.18, 0.42, m - 0.22, 0.4, 0.52, claro)
    p.bloqueio(-m, -0.42, m, 0.42, 0.88)


def planta(p, altura=1.5):
    p.cilindro(0, 0, 0, 0.42, 0.18, 0.25, (190, 96, 62))
    p.cilindro(0, 0, 0.4, altura * 0.6, 0.03, 0.03, MADEIRA_ESCURA, 5)
    for a, b, h in ((0, 0, 1.0), (0.2, 0.1, 0.78), (-0.18, 0.12, 0.72), (0.04, -0.2, 0.68)):
        p.esfera(a, b, altura * h, 0.22, VERDE, 0.28)
    p.bloqueio(-0.22, -0.22, 0.22, 0.22, altura)


def estante(p, largura=2.0, altura=2.2):
    m = largura / 2
    p.caixa(-m, -0.18, 0, m, -0.14, altura, MADEIRA_ESCURA)
    for lado in (-m, m - 0.05):
        p.caixa(lado, -0.18, 0, lado + 0.05, 0.18, altura, MADEIRA)
    prateleiras = int(altura / 0.42)
    for i in range(prateleiras + 1):
        h = i * (altura - 0.04) / prateleiras
        p.caixa(-m, -0.18, h, m, 0.18, h + 0.04, MADEIRA)
        if i < prateleiras:
            a, k = -m + 0.08, i
            while a < m - 0.2:
                w = 0.07 + 0.03 * (k % 3)
                p.caixa(a, -0.13, h + 0.04, a + w * 0.9, 0.12, h + 0.24 + 0.03 * (k % 4), ROUPAS[(k * 3 + i) % 5])
                a, k = a + w, k + 1
    p.bloqueio(-m, -0.18, m, 0.18, altura)


def mesa(p, comprimento=1.0, largura=1.0, cor=MADEIRA, cadeiras=True, pessoas=0):
    """Mesa retangular com cadeiras dos dois lados do eixo b."""
    m, l = comprimento / 2, largura / 2
    p.caixa(-m, -l, 0.7, m, l, 0.76, cor)
    for a in (-m + 0.1, m - 0.16):
        for b in (-l + 0.1, l - 0.16):
            p.caixa(a, b, 0, a + 0.06, b + 0.06, 0.7, MADEIRA_ESCURA)
    p.bloqueio(-m, -l, m, l, 0.76)
    if not cadeiras:
        return
    lugares = max(1, int(comprimento / 0.8))
    outro = Peca(p.andar, p.u, p.v)
    outro.c, outro.s = -p.c, -p.s
    n = 0
    for lado in (p, outro):
        for i in range(lugares):
            a = -m + comprimento * (i + 0.5) / lugares
            cadeira(lado, a, -l - 0.3)
            if n < pessoas:
                pessoa_sentada(lado, a, -l - 0.3, n + int(abs(p.u * 3 + p.v)))
                lado.bloqueio(a - 0.3, -l - 0.55, a + 0.3, -l, 1.3)
            n += 1


def servidor(p):
    p.caixa(-0.35, -0.45, 0, 0.35, 0.45, 2.1, (40, 44, 54))
    for i in range(9):
        h = 0.2 + i * 0.2
        p.caixa(-0.3, 0.45, h, 0.3, 0.47, h + 0.13, (66, 72, 86))
        p.caixa(-0.26, 0.47, h + 0.05, -0.2, 0.48, h + 0.09, (90, 240, 130), brilho=True)
        p.caixa(-0.16, 0.47, h + 0.05, -0.1, 0.48, h + 0.09,
                (250, 190, 70) if i % 3 else (240, 80, 80), brilho=True)
    p.bloqueio(-0.35, -0.45, 0.35, 0.48, 2.1)


def cama(p, cor=(96, 140, 206)):
    p.caixa(-0.75, -1.0, 0.05, 0.75, 1.0, 0.28, MADEIRA)
    p.caixa(-0.72, -0.98, 0.28, 0.72, 0.98, 0.52, BRANCO)
    p.caixa(-0.74, -0.98, 0.5, 0.74, 0.35, 0.56, cor)
    for a in (-0.36, 0.36):
        p.caixa(a - 0.28, 0.5, 0.52, a + 0.28, 0.9, 0.64, (255, 255, 255))
    p.caixa(-0.8, 1.0, 0.05, 0.8, 1.06, 1.05, MADEIRA_ESCURA)
    p.bloqueio(-0.75, -1.0, 0.75, 1.06, 0.6)


def esteira(p):
    p.caixa(-0.4, -0.9, 0.05, 0.4, 0.8, 0.2, GRAFITE)
    p.caixa(-0.3, -0.85, 0.2, 0.3, 0.7, 0.22, (30, 30, 34))
    for a in (-0.4, 0.34):
        p.caixa(a, 0.62, 0.2, a + 0.06, 0.7, 1.2, METAL)
        p.caixa(a, 0.05, 0.92, a + 0.06, 0.7, 0.98, METAL)
    p.caixa(-0.4, 0.6, 1.15, 0.4, 0.72, 1.45, GRAFITE)
    p.caixa(-0.25, 0.59, 1.2, 0.25, 0.6, 1.4, (110, 230, 150), brilho=True)
    p.bloqueio(-0.4, -0.9, 0.4, 0.8, 1.2)


def balcao(p, comprimento=3.0, cor=MADEIRA):
    m = comprimento / 2
    p.caixa(-m, -0.3, 0, m, 0.3, 1.0, cor)
    p.caixa(-m - 0.06, -0.36, 1.0, m + 0.06, 0.36, 1.08, BRANCO)
    p.bloqueio(-m, -0.36, m, 0.36, 1.08)


def poltrona(p, cor=(150, 40, 50)):
    p.caixa(-0.38, -0.35, 0.05, 0.38, 0.35, 0.42, cor)
    p.caixa(-0.38, -0.42, 0.05, 0.38, -0.24, 1.0, cor)
    for lado in (-1, 1):
        p.caixa(lado * 0.4, -0.2, 0.04, lado * 0.27, 0.37, 0.62, GRAFITE)
    p.bloqueio(-0.38, -0.42, 0.38, 0.35, 1.0)


def puff(p, cor):
    p.esfera(0, 0, 0.26, 0.5, cor, 0.32)
    p.bloqueio(-0.4, -0.4, 0.4, 0.4, 0.5)


def maquina(p, cor=(196, 52, 58)):
    """Máquina de venda de lanches."""
    p.caixa(-0.5, -0.4, 0, 0.5, 0.4, 1.95, cor)
    p.caixa(-0.42, 0.4, 0.6, 0.2, 0.42, 1.8, (196, 226, 240), brilho=True)
    for i in range(4):
        for j in range(4):
            p.caixa(-0.38 + j * 0.14, 0.42, 0.68 + i * 0.28, -0.29 + j * 0.14, 0.44,
                    0.84 + i * 0.28, ROUPAS[(i + j) % 5])
    p.bloqueio(-0.5, -0.4, 0.5, 0.44, 1.95)


def rede(p):
    """Rede de descanso entre dois postes."""
    cores = ((232, 120, 80), (250, 220, 130), (90, 170, 180))
    for a in (-1.4, 1.4):
        p.cilindro(a, 0, 0, 1.6, 0.06, 0.06, MADEIRA_ESCURA)
    for i in range(28):
        a0, a1 = -1.4 + i * 0.1, -1.3 + i * 0.1
        meio = (a0 + a1) / 2
        h = 0.5 + 0.9 * (meio / 1.4) ** 2
        largura = 0.42 * (1 - 0.7 * abs(meio / 1.4) ** 3)
        p.caixa(a0, -largura, h, a1, largura, h + 0.13, cores[i // 2 % 3])
    p.bloqueio(-1.45, -0.35, 1.45, 0.35, 1.0)
