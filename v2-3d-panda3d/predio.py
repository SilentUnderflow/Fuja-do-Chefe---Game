"""As duas torres: estrutura, escadas, elevadores e a decoração dos 14 andares."""
from dataclasses import dataclass

from panda3d.core import TextNode, TransparencyAttrib

import moveis as m
from malha import Malha
from moveis import BRANCO, GRAFITE, MADEIRA, MADEIRA_ESCURA, METAL, Peca
from mundo import (ANDARES, LARGURA_TORRE, MEIA_FRENTE, PE_DIREITO, POCO, TORRE_A,
                   TORRE_B, andar_em, para_mundo, torre_em, z_andar)

LAJE = 0.3
TETO = PE_DIREITO - LAJE    # altura livre dentro de cada andar

NOMES_TORRE = {TORRE_A: "Torre A", TORRE_B: "Torre B"}
NOMES_ANDAR = {
    TORRE_A: ["Recepção", "Escritório (sua mesa)", "Call center", "Salas de reunião",
              "TI e servidores", "RH e descompressão", "Diretoria"],
    TORRE_B: ["Café", "Restaurante", "Academia", "Arquivo e biblioteca",
              "Loja de colchões", "Coworking", "Cinema"],
}
CORES_PISO = {
    TORRE_A: [(206, 200, 190), (120, 136, 156), (150, 128, 150), (170, 136, 100),
              (112, 122, 130), (150, 176, 140), (132, 62, 60)],
    TORRE_B: [(196, 160, 120), (206, 186, 156), (92, 98, 110), (150, 110, 78),
              (196, 204, 220), (180, 168, 140), (72, 58, 88)],
}


@dataclass
class Soneca:
    """Um lugar bom para dormir."""
    nome: str
    x: float
    y: float
    z: float
    bonus: int
    descoberto: bool = False


def fonte(base):
    """Uma fonte do Windows com acentos; se faltar, usa a do Panda3D."""
    for arquivo in ("/c/Windows/Fonts/segoeuib.ttf", "/c/Windows/Fonts/arialbd.ttf"):
        f = base.loader.loadFont(arquivo, okMissing=True)
        if f and f.isValid():
            f.setPixelsPerUnit(64)
            return f
    return TextNode.getDefaultFont()


def placa(pai, fonte_, texto, x, y, z, direcao, tamanho, cor=(1, 1, 1, 1)):
    """Texto 3D legível por quem olha na direção dada (em graus)."""
    t = TextNode("placa")
    t.setFont(fonte_)
    t.setText(texto)
    t.setAlign(TextNode.ACenter)
    t.setTextColor(*cor)
    no = pai.attachNewNode(t.generate())
    no.setPos(x, y, z)
    no.setH(direcao)
    no.setScale(tamanho)
    return no


class Andar:
    """Desenha em medidas da torre (u, v, altura) e registra as colisões."""

    def __init__(self, predio, torre, andar):
        self.predio, self.torre, self.andar = predio, torre, andar
        self.z = z_andar(andar)
        self.malha, self.mundo = predio.malha, predio.mundo

    def caixa(self, u0, v0, h0, u1, v1, h1, cor, solido=True, opaco=True, brilho=False):
        x0, _ = para_mundo(self.torre, u0, 0)
        x1, _ = para_mundo(self.torre, u1, 0)
        v0, v1 = min(v0, v1), max(v0, v1)
        self.malha.caixa(x0, v0, self.z + h0, x1, v1, self.z + h1, cor, brilho)
        if solido:
            self.mundo.solido(x0, v0, self.z + h0, x1, v1, self.z + h1, opaco)

    def bloqueio(self, u0, v0, h0, u1, v1, h1, opaco=True):
        x0, _ = para_mundo(self.torre, u0, 0)
        x1, _ = para_mundo(self.torre, u1, 0)
        self.mundo.solido(x0, v0, self.z + h0, x1, v1, self.z + h1, opaco)

    def cilindro(self, u, v, h0, h1, r0, r1, cor, lados=8):
        x, y = para_mundo(self.torre, u, v)
        self.malha.cilindro(x, y, self.z + h0, self.z + h1, r0, r1, cor, lados)

    def esfera(self, u, v, h, r, cor, rz):
        x, y = para_mundo(self.torre, u, v)
        self.malha.esfera(x, y, self.z + h, r, r, rz, cor, 8)

    def peca(self, u, v, giro=0):
        return Peca(self, u, v, giro)

    def soneca(self, nome, u, v, bonus):
        x, y = para_mundo(self.torre, u, v)
        self.predio.sonecas.append(Soneca(nome, x, y, self.z, bonus))

    def texto(self, texto, u, v, h, tamanho, cor=(1, 1, 1, 1), olhando="fundo"):
        x, y = para_mundo(self.torre, u, v)
        direcao = {"fundo": -90 * self.torre, "jardim": 90 * self.torre,
                   "norte": 0, "sul": 180}[olhando]
        placa(self.predio.no, self.predio.fonte, texto, x, y, self.z + h, direcao, tamanho, cor)

    def vidro(self, u0, v0, h0, u1, v1, h1):
        x0, _ = para_mundo(self.torre, u0, 0)
        x1, _ = para_mundo(self.torre, u1, 0)
        self.predio.vidros.caixa(x0, v0, self.z + h0, x1, v1, self.z + h1, (120, 178, 206, 70))
        self.mundo.solido(x0, v0, self.z + h0, x1, v1, self.z + h1, opaco=False)


class Predio:
    def __init__(self, pai, mundo, fonte_):
        self.no = pai.attachNewNode("predio")
        self.mundo, self.fonte = mundo, fonte_
        self.sonecas = []
        self.moveis = {}                    # (torre, andar) -> móveis daquele andar
        self.vidros = Malha()
        for torre in (TORRE_A, TORRE_B):
            for n in range(ANDARES):
                self.malha = Malha()
                andar = Andar(self, torre, n)
                self._estrutura(andar)
                self._escada(andar)
                self._elevador_e_banheiro(andar)
                self.malha.criar_no(self.no, f"andar{torre}{n}")
                self.malha = andar.malha = Malha()
                DECORACAO[torre][n](andar)
                self.moveis[torre, n] = self.malha.criar_no(self.no, f"moveis{torre}{n}")
            self._cobertura(torre)
        vidro = self.vidros.criar_no(self.no, "vidros")
        vidro.setTransparency(TransparencyAttrib.MAlpha)
        vidro.setDepthWrite(False)
        vidro.setBin("transparent", 10)

    def mostrar_perto(self, x, y, z):
        """Esconde os móveis que não dá para ver direito, para o jogo ficar leve."""
        aqui, meu = torre_em(x, y), andar_em(z)
        for (torre, n), no in self.moveis.items():
            alcance = 1 if aqui is not None else 2
            if abs(n - meu) <= alcance:
                no.show()
            else:
                no.hide()

    # ---------- estrutura ----------
    def _estrutura(self, a):
        L, F, n = LARGURA_TORRE, MEIA_FRENTE, a.andar
        piso = CORES_PISO[a.torre][n]
        borda = (214, 208, 196) if a.torre == TORRE_A else (186, 200, 206)
        if n == 0:
            a.caixa(0, -F, -0.05, L, F, 0, piso)
        else:
            u0, v0, u1, v1 = POCO
            for r in ((0, -F, u0, F), (u1, -F, L, F), (u0, -F, u1, v0), (u0, v1, u1, F)):
                a.caixa(*r[:2], -LAJE, *r[2:], -0.01, (232, 230, 224))
            for r in ((0.1, -F + 0.1, u0, F - 0.1), (u0, -F + 0.1, L, v0), (u0, v1, L, F - 0.1)):
                a.caixa(*r[:2], -0.01, *r[2:], 0, piso)
        # Friso externo entre os andares
        for r in ((-0.15, -F - 0.15, 0.05, F + 0.15), (-0.15, -F - 0.15, L, -F + 0.05),
                  (-0.15, F - 0.05, L, F + 0.15)):
            a.caixa(*r[:2], TETO, *r[2:], TETO + LAJE + 0.12, borda, solido=False)
        # Ladrilhos
        escuro = tuple(int(c * 0.93) for c in piso)
        for i in range(9):
            for j in range(14):
                if (i + j) % 2:
                    a.caixa(0.2 + i * 2, -14 + j * 2 + 0.1 * (j == 0), 0,
                            2.2 + i * 2, -12 + j * 2 - 0.1 * (j == 13), 0.004, escuro, solido=False)
        # Luzes no teto
        for u in (4, 9, 14):
            for v in (-10, -5, 0, 5, 10):
                a.caixa(u - 0.6, v - 0.3, TETO - 0.04, u + 0.6, v + 0.3, TETO, (255, 252, 236),
                        solido=False, brilho=True)
        # Fundo de concreto e fachadas de vidro com colunas
        a.caixa(L - 0.1, -F, 0, L + 0.15, F, TETO + LAJE, borda)
        for v in range(-14, 15, 4):
            a.caixa(-0.1, v - 0.12, 0, 0.15, v + 0.12, TETO, borda)
        for u in range(4, 24, 4):
            for v in (-F, F):
                a.caixa(u - 0.12, v - 0.12, 0, u + 0.12, v + 0.12, TETO, borda)
        for v in (-F, F):
            a.vidro(0.1, v - 0.04, 0, L, v + 0.04, TETO)
        if n:
            a.vidro(-0.04, -F, 0, 0.04, F, TETO)
        else:
            a.vidro(-0.04, -F, 0, 0.04, -2, TETO)
            a.vidro(-0.04, 2, 0, 0.04, F, TETO)
            a.vidro(-0.04, -2, 2.6, 0.04, 2, TETO)
            a.caixa(-2.4, -2.6, 2.75, 0, 2.6, 2.95, (60, 66, 78), solido=False)
            for v in (-2.4, 2.4):
                a.cilindro(-2.2, v, 0, 2.75, 0.08, 0.08, METAL)
                a.bloqueio(-2.3, v - 0.1, 0, -2.1, v + 0.1, 2.75)
            a.texto(NOMES_TORRE[a.torre].upper(), -2.45, 0, 3.05, 0.9)

    def _escada(self, a):
        u0, v0, u1, v1 = POCO
        parede = (222, 214, 200)
        a.caixa(u0 - 0.15, v0, 0, u0, v1 + 0.1, TETO + LAJE, parede)
        a.caixa(u0 - 0.15, v1, 0, LARGURA_TORRE - 0.1, v1 + 0.1, TETO, parede)
        a.caixa(u1, v0, 0, u1 + 0.1, v1, TETO + LAJE, parede)
        a.caixa(22.06, v0 + 0.02, 0, 22.14, 7.7, TETO + LAJE, (232, 226, 214))
        a.texto("ESCADA", 22.1, v0 - 0.02, 2.75, 0.32, (0.2, 0.5, 0.3, 1), "norte")
        a.caixa(u0, v0 - 0.01, 2.6, u1, v0 + 0.03, TETO, BRANCO, solido=False)
        if a.andar == ANDARES - 1:
            a.caixa(u0, v0, 0, 22.1, v0 + 0.08, 1.1, METAL)
            return
        meio, cor = PE_DIREITO / 2, (176, 170, 160)
        for i in range(9):
            tom = cor if i % 2 else (190, 184, 174)
            a.caixa(u0, 5 + 0.3 * i, 0.2 * (i + 1) - 0.25, 22.06, 5.3 + 0.3 * i, 0.2 * (i + 1), tom)
            h = meio + 0.2 * (i + 1)
            a.caixa(22.14, 7.4 - 0.3 * i, h - 0.25, u1, 7.7 - 0.3 * i, h, tom)
        a.caixa(u0, 7.7, meio - 0.25, u1, v1, meio, cor)
        if a.andar == 0:
            a.caixa(22.14, v0, 0, u1, 7.7, 1.7, parede)

    def _elevador_e_banheiro(self, a):
        a.caixa(22, 0, 0, 23.9, 2.4, TETO, (204, 198, 188))
        a.caixa(21.96, 0.4, 0, 22, 2.0, 2.2, (120, 126, 136), solido=False)
        for v in (0.46, 1.23):
            a.caixa(21.93, v, 0.03, 21.96, v + 0.71, 2.14, (186, 194, 202), solido=False)
        a.caixa(21.94, 2.12, 1.0, 22, 2.24, 1.3, GRAFITE, solido=False)
        a.caixa(21.92, 2.15, 1.18, 21.94, 2.21, 1.24, (255, 190, 60), solido=False, brilho=True)
        a.texto(f"{a.andar + 1}º", 21.93, 1.2, 2.4, 0.5, (0.75, 0.15, 0.12, 1))

        # Banheiro: porta na parede v = -8
        azulejo = (206, 226, 230)
        a.caixa(18, -14, 0, 18.12, -8, TETO, azulejo)
        a.caixa(18, -8.12, 0, 19, -8, TETO, azulejo)
        a.caixa(20.3, -8.12, 0, 23.9, -8, TETO, azulejo)
        a.caixa(19, -8.12, 2.2, 20.3, -8, TETO, azulejo)
        a.texto("BANHEIRO", 19.65, -7.97, 2.4, 0.25, (0.15, 0.35, 0.5, 1), "sul")
        for i in range(2):
            v = -13.6 + i * 2
            a.caixa(21.6, v + 1.7, 0.15, 23.9, v + 1.76, 2.1, (120, 160, 170))
            p = a.peca(23.2, v + 0.8, 1)
            p.caixa(-0.22, -0.2, 0, 0.22, 0.3, 0.42, BRANCO)
            p.caixa(-0.26, -0.5, 0, 0.26, -0.2, 0.95, BRANCO)
            p.bloqueio(-0.26, -0.5, 0.26, 0.3, 0.6)
        a.caixa(18.12, -13, 0.8, 18.6, -10, 0.92, BRANCO)
        a.caixa(18.12, -13, 1.2, 18.14, -10, 2.1, (190, 220, 236), solido=False, brilho=True)

        # Copa atrás da escada e cantinho dos lanches
        a.caixa(20.4, 13.2, 0, 23.8, 13.8, 0.92, MADEIRA)
        a.caixa(21, 13.3, 0.92, 21.5, 13.7, 1.35, GRAFITE, solido=False)
        a.caixa(22.6, 13.2, 0.92, 23.6, 13.8, 0.95, METAL, solido=False)
        m.maquina(a.peca(23.4, -5.2, 1), ((196, 52, 58), (52, 100, 180))[a.andar % 2])
        m.planta(a.peca(23.4, -1))
        a.texto(NOMES_ANDAR[a.torre][a.andar], 21.97, 1.2, 2.95, 0.22, (0.2, 0.22, 0.28, 1))

    def _cobertura(self, torre):
        self.malha = Malha()
        a = Andar(self, torre, ANDARES - 1)
        L, F, h = LARGURA_TORRE, MEIA_FRENTE, TETO
        a.caixa(-0.15, -F - 0.15, h, L + 0.15, F + 0.15, h + 0.35, (150, 150, 150))
        for r in ((-0.15, -F - 0.15, 0.1, F + 0.15), (L - 0.1, -F - 0.15, L + 0.15, F + 0.15),
                  (0, -F - 0.15, L, -F + 0.1), (0, F - 0.1, L, F + 0.15)):
            a.caixa(*r[:2], h + 0.35, *r[2:], h + 1.2, (214, 208, 196))
        a.caixa(16, -3, h + 0.35, 22, 3, h + 2.6, (176, 178, 180))
        a.cilindro(6, 8, h + 0.35, h + 2.8, 1.5, 1.5, (110, 150, 190), 14)
        letra = "A" if torre == TORRE_A else "B"
        a.caixa(0.3, -2.2, h + 1.2, 0.5, 2.2, h + 5, (48, 54, 70))
        a.texto(letra, 0.25, 0, h + 1.9, 3.6, (1, 0.84, 0.36, 1))
        self.malha.criar_no(self.no, "cobertura")


# ---------- decoração dos andares ----------
# Área livre: u de 0.5 a 18, v de -13.5 a 13.5. O corredor (v entre -2 e 2)
# e a faixa u de 18 a 22 ficam vazios para dar passagem.

def recepcao(a):
    m.balcao(a.peca(15.5, 0, 1), 4, MADEIRA_ESCURA)
    m.pessoa_sentada(a.peca(16.4, 0, 1), 0, 0, 3, 0.75)
    a.bloqueio(16.1, -0.4, 0, 16.7, 0.4, 1.5)
    a.caixa(5, -11, 0, 11, -5, 0.01, (110, 60, 70), solido=False)
    m.sofa(a.peca(8, -10.5), (70, 110, 150))
    m.sofa(a.peca(5.2, -8, 3), (70, 110, 150))
    m.mesa(a.peca(8, -8), 1.2, 0.7, cadeiras=False)
    for u, v in ((1.2, -13), (1.2, 13), (1.2, -3), (1.2, 3), (17, 13)):
        m.planta(a.peca(u, v), 1.8)
    m.mesa(a.peca(6, 8), 1.0, 1.0, pessoas=2)
    m.mesa(a.peca(11, 8), 1.0, 1.0)
    a.soneca("Sofá da recepção", 8, -9.7, 2)


def escritorio(a):
    n = 0
    for u in (4, 8, 12):
        for v in (-11, -7.5, -4, 5, 8.5, 12):
            sua = (u, v) == (8, -4)
            m.estacao(a.peca(u, v), n, ocupada=not sua and n % 4 != 3,
                      cor_divisoria=(214, 160, 70) if sua else (120, 150, 170))
            n += 1
    m.planta(a.peca(1.2, 2.5))
    m.estante(a.peca(16.8, -9, 1))
    m.estante(a.peca(16.8, 9, 1))
    a.soneca("Sua própria mesa", 8, -4.8, 1)


def call_center(a):
    n = 1
    for u in range(3, 16, 2):
        for v in (-10.5, -5, 5.5, 11):
            m.estacao(a.peca(u, v), n, ocupada=n % 5 != 0, cor_divisoria=(176, 120, 170))
            n += 1
    a.caixa(17.2, 6, 0, 17.3, 12, 2.6, (70, 60, 90))
    a.texto("SUA LIGAÇÃO É MUITO", 17.18, 9, 1.75, 0.42)
    a.texto("IMPORTANTE. AGUARDE.", 17.18, 9, 1.2, 0.42)
    m.puff(a.peca(16.5, -12), (240, 170, 70))
    a.soneca("Cantinho do 'aguarde na linha'", 16.5, -11, 2)


def reunioes(a):
    parede = (226, 216, 198)
    for lado in (-1, 1):
        a.caixa(2, lado * 3, 0, 5, lado * 3.1, TETO, parede)
        a.caixa(6.5, lado * 3, 0, 12.5, lado * 3.1, TETO, parede)
        a.caixa(14, lado * 3, 0, 17.5, lado * 3.1, TETO, parede)
        a.caixa(9.5, lado * 3, 0, 9.6, lado * 13.95, TETO, parede)
        a.caixa(17.4, lado * 3, 0, 17.5, lado * 13.95, TETO, parede)
        a.caixa(2, lado * 3, 0, 2.1, lado * 13.95, TETO, parede)
    for i, (u, v) in enumerate(((5.8, -8.5), (13.4, -8.5), (5.8, 8.5), (13.4, 8.5))):
        m.mesa(a.peca(u, v, 1), 4, 1.4, MADEIRA_ESCURA, pessoas=(5, 0, 0, 7)[i])
        lado = -1 if v < 0 else 1
        a.caixa(u - 1.2, lado * 13.6, 0.9, u + 1.2, lado * 13.7, 2.3, BRANCO, solido=False)
        for k in range(4):
            a.caixa(u - 0.9 + k * 0.5, lado * 13.58, 1.1, u - 0.6 + k * 0.5, lado * 13.6,
                    1.4 + 0.2 * k, m.ROUPAS[k], solido=False)
    a.soneca("Debaixo da mesa de reunião", 13.4, -11.2, 3)


def ti(a):
    for u in (3, 5.5, 8):
        for v in (-12.5, -11.7, -10.9, -10.1, -8, -7.2, -6.4, -5.6):
            m.servidor(a.peca(u, v, 1))
    n = 2
    for u in (4, 8, 12):
        for v in (5.5, 9.5):
            m.estacao(a.peca(u, v), n, ocupada=n % 3 != 0, cor_divisoria=(60, 80, 90))
            n += 1
    for i, (u, v) in enumerate(((13, -11), (13.6, -11), (13.3, -10.4), (15, -6))):
        a.caixa(u, v, 0, u + 0.55, v + 0.5, 0.45 + 0.1 * i, (190, 146, 94))
    m.puff(a.peca(1.3, -9), (70, 200, 160))
    a.soneca("Atrás dos servidores quentinhos", 1.4, -8, 3)


def rh(a):
    cores = ((240, 110, 90), (90, 170, 220), (250, 200, 80), (130, 200, 120))
    a.caixa(3, -12, 0, 12, -4, 0.01, (230, 200, 120), solido=False)
    for i, (u, v) in enumerate(((5, -10), (7.5, -11), (10, -9.5), (6, -6.5), (9.3, -6))):
        m.puff(a.peca(u, v), cores[i % 4])
    p = a.peca(14.8, -8)      # mesa de pingue-pongue
    p.caixa(-0.8, -1.4, 0.7, 0.8, 1.4, 0.76, (40, 110, 80))
    p.caixa(-0.85, -0.02, 0.76, 0.85, 0.02, 0.92, BRANCO)
    p.caixa(-0.5, -1, 0, 0.5, 1, 0.7, GRAFITE)
    p.bloqueio(-0.8, -1.4, 0.8, 1.4, 0.92)
    for i, u in enumerate((4, 8, 12)):
        m.estacao(a.peca(u, 7), i + 1, cor_divisoria=(230, 150, 130))
    a.caixa(5, 13.7, 1, 12, 13.8, 2.4, (240, 120, 90), solido=False)
    a.texto("AQUI SOMOS UMA FAMÍLIA", 8.5, 13.68, 1.55, 0.45, olhando="norte")
    a.soneca("Puffs da descompressão", 7.6, -8.6, 2)


def diretoria(a):
    ouro = (226, 186, 90)
    a.caixa(12, 3, 0, 12.1, 6.5, TETO, MADEIRA_ESCURA)
    a.caixa(12, 8.5, 0, 12.1, 13.95, TETO, MADEIRA_ESCURA)
    a.caixa(2, 3, 0, 12.1, 3.1, TETO, MADEIRA_ESCURA)
    a.caixa(3, 5, 0, 10.5, 12, 0.01, (60, 40, 70), solido=False)
    p = a.peca(5.5, 8.5, 1)
    p.caixa(-1.3, -0.5, 0, 1.3, 0.5, 0.78, MADEIRA_ESCURA)
    p.caixa(-1.4, -0.6, 0.78, 1.4, 0.6, 0.85, MADEIRA)
    p.caixa(-0.35, 0.3, 0.85, 0.35, 0.4, 1.0, ouro)
    p.bloqueio(-1.4, -0.6, 1.4, 0.6, 0.85)
    m.poltrona(a.peca(3.6, 8.5, 3), (40, 32, 36))
    m.estante(a.peca(7, 13.6, 2), 3)
    a.caixa(12.1, 9.6, 1.0, 12.14, 11.6, 2.6, ouro, solido=False)
    a.texto("CHEFE DO ANO", 11.98, 10.6, 1.7, 0.3, (1, 0.85, 0.4, 1))
    m.mesa(a.peca(8, -8, 1), 6, 1.6, MADEIRA_ESCURA)
    for u, v in ((1.2, -13), (1.2, 13), (16.5, -12.5), (16.5, 12.5)):
        m.planta(a.peca(u, v), 2)
    m.sofa(a.peca(16.6, -7, 1), (90, 60, 50))
    a.soneca("A CADEIRA DO CHEFE", 3.6, 9.6, 5)


def cafe(a):
    m.balcao(a.peca(14.5, 8, 1), 6)
    a.caixa(16.8, 5, 0, 17.3, 11, 2.2, MADEIRA_ESCURA)
    for i in range(10):
        a.cilindro(16.65, 5.4 + i * 0.55, 1.4, 1.6, 0.08, 0.1, m.ROUPAS[i % 5])
    a.caixa(14.3, 6, 1.08, 14.8, 6.8, 1.6, METAL, solido=False)
    a.texto("CAFÉ BOCEJO", 16.78, 8, 2.35, 0.6, (0.45, 0.25, 0.12, 1))
    for i, (u, v) in enumerate(((4, 5), (4, 9.5), (9, 5), (9, 9.5), (4, -5), (4, -10))):
        m.mesa(a.peca(u, v), 0.9, 0.9, pessoas=i % 3)
    for i, (u, v) in enumerate(((11, -11), (13.5, -11))):
        m.poltrona(a.peca(u, v), (120, 80, 60))
    m.sofa(a.peca(12.2, -5.5, 2), (92, 120, 90))
    m.planta(a.peca(16.8, -12.5), 2)
    a.soneca("Sofá do Café Bocejo", 12.2, -6.5, 2)


def restaurante(a):
    for i, u in enumerate((3.5, 7.5, 11.5)):
        for j, v in enumerate((-10.5, -6, 6, 10.5)):
            m.mesa(a.peca(u, v), 1.8, 0.9, pessoas=(i + j) % 5)
    m.balcao(a.peca(16.5, -8, 1), 7, METAL)
    for i in range(6):
        a.caixa(16.3, -11 + i, 1.08, 16.8, -10.3 + i, 1.14, m.ROUPAS[i % 5], solido=False)
    m.sofa(a.peca(16.6, 9, 1), (170, 70, 60), 2.8)
    a.texto("HOJE: STROGONOFF", 23.86, -3, 2.0, 0.35, (0.5, 0.2, 0.15, 1))
    a.soneca("Banco do restaurante pós-almoço", 15.6, 9, 2)


def academia(a):
    for v in (-12, -10.4, -8.8, -7.2, -5.6):
        m.esteira(a.peca(2.4, v, 1))
    for i, (u, v) in enumerate(((8, -10), (8, -6), (12, -10), (12, -6))):
        p = a.peca(u, v)
        p.caixa(-0.18, -0.6, 0.35, 0.18, 0.7, 0.45, (180, 50, 50))
        p.caixa(-0.8, 0.5, 1.0, 0.8, 0.55, 1.05, METAL)
        for lado in (-0.8, 0.65):
            p.caixa(lado, 0.35, 0.85, lado + 0.15, 0.7, 1.2, GRAFITE)
        p.bloqueio(-0.8, -0.6, 0.8, 0.7, 1.1)
    for i, u in enumerate((3, 5, 7, 9, 11)):
        a.caixa(u - 0.4, 5, 0, u + 0.4, 7, 0.03, m.ROUPAS[i], solido=False)
    for i in range(6):
        a.esfera(15.5, 5 + i * 0.9, 0.32, 0.32, m.ROUPAS[i % 5], 0.32)
    a.bloqueio(15.2, 4.7, 0, 15.8, 9.8, 0.62)
    a.caixa(3, 13.8, 0.3, 14, 13.85, 2.4, (190, 216, 230), solido=False, brilho=True)
    a.texto("SEM DOR, SEM SONECA", 23.86, -3, 2.0, 0.35, (0.8, 0.3, 0.1, 1))
    a.soneca("Colchonete de ioga", 7, 7.6, 2)


def arquivo(a):
    for u in (3, 6, 9, 12):
        for v in (-11.5, -8.5, -5.5):
            m.estante(a.peca(u, v, 1), 2.6)
            m.estante(a.peca(u + 0.37, v, 3), 2.6)
    for u in (4, 9):
        m.mesa(a.peca(u, 6), 2.4, 1.1, pessoas=1)
    for i in range(6):
        a.caixa(2 + i * 2, 12.8, 0, 3.2 + i * 2, 13.6, 1.4, METAL)
        a.caixa(2.2 + i * 2, 12.78, 0.9, 3.0 + i * 2, 12.8, 1.2, BRANCO, solido=False)
    m.poltrona(a.peca(15.5, -12.5), (80, 100, 70))
    a.soneca("Poltrona no fundo do arquivo", 15.5, -11.5, 3)


def colchoes(a):
    cores = ((96, 140, 206), (220, 130, 140), (130, 180, 130), (230, 190, 100))
    i = 0
    for u in (3.5, 7.5, 11.5):
        for v in (-10.5, -5.5, 6, 11):
            m.cama(a.peca(u, v), cores[i % 4])
            i += 1
    m.balcao(a.peca(16.2, 7, 1), 2.4)
    a.caixa(17.3, -12, 0.8, 17.4, -4, 2.6, (60, 80, 130))
    a.texto("TESTE GRÁTIS*", 17.28, -8, 1.8, 0.7)
    a.texto("*por 5 minutos", 17.28, -8, 1.2, 0.35)
    a.soneca("Colchão do mostruário", 7.5, -8.2, 4)


def coworking(a):
    for u in (4, 10):
        m.mesa(a.peca(u, -8, 1), 5, 1.4, pessoas=6)
    for i, (u, v) in enumerate(((4, 6), (8, 6), (12, 6))):
        p = a.peca(u, v)
        p.caixa(-1, 0.9, 0, 1, 1, 2.2, m.ROUPAS[i + 1])
        for lado in (-1, 0.9):
            p.caixa(lado, -0.6, 0, lado + 0.1, 1, 2.2, m.ROUPAS[i + 1])
        p.bloqueio(-1, 0.9, 1, 1, 2.2)
        p.bloqueio(-1, -0.6, -0.9, 1, 2.2)
        p.bloqueio(0.9, -0.6, 1, 1, 2.2)
        p.caixa(-0.9, 0.5, 0.7, 0.9, 0.9, 0.76, MADEIRA)
    m.rede(a.peca(8, 11))
    for u in (5, 11):
        m.planta(a.peca(u, 12), 2.1)
    a.soneca("Rede do coworking 'criativo'", 8, 10.2, 4)


def cinema(a):
    a.caixa(2, -13.7, 0.5, 15, -13.6, 3.0, (236, 240, 250), solido=False, brilho=True)
    a.texto("FIM", 8.5, -13.58, 1.3, 1.2, (0.1, 0.1, 0.15, 1), "sul")
    a.caixa(1.6, -13.8, 0.3, 15.4, -13.72, 3.2, (30, 26, 36), solido=False)
    for v in (-9, -7.4, -5.8, -4.2, 4, 5.6, 7.2):
        for i in range(12):
            if i != 6:
                m.poltrona(a.peca(3 + i, v, 2))
    m.balcao(a.peca(16.4, 8, 1), 3, (190, 50, 50))
    for i in range(3):
        a.cilindro(16.4, 7.2 + i * 0.7, 1.08, 1.4, 0.1, 0.15, (240, 220, 130))
    a.soneca("Última fila do cinema", 9, 8.2, 3)


DECORACAO = {
    TORRE_A: [recepcao, escritorio, call_center, reunioes, ti, rh, diretoria],
    TORRE_B: [cafe, restaurante, academia, arquivo, colchoes, coworking, cinema],
}
