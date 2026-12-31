"""Regras físicas do mundo: medidas, colisão, linha de visão e caminhos."""
import heapq
import math

# ---------- medidas (em metros) ----------
ANDARES = 7
PE_DIREITO = 3.6            # altura de cada andar
Z_TERREO = 0.05
RECUO = 20                  # distância do centro da rotatória até cada torre
LARGURA_TORRE = 24          # u: da fachada do jardim até o fundo
MEIA_FRENTE = 14            # v: de -14 a 14
LIMITE_X, LIMITE_Y = 51, 33
TORRE_A, TORRE_B = -1, 1    # lado do mapa em que cada torre fica

# Buraco da escada: (u0, v0, u1, v1)
POCO = (20.5, 5.0, 23.7, 9.2)

DEGRAU_MAXIMO = 0.35
RAIO_CORPO = 0.3
ALTURA_CORPO = 1.7
CELULA = 2.0                # tamanho do quadriculado de busca de colisões


def z_andar(andar):
    return Z_TERREO + andar * PE_DIREITO


def para_mundo(torre, u, v):
    return torre * (RECUO + u), v


def torre_em(x, y):
    """Devolve a torre naquele ponto ou None se for o jardim."""
    if RECUO <= abs(x) <= RECUO + LARGURA_TORRE and abs(y) <= MEIA_FRENTE:
        return TORRE_A if x < 0 else TORRE_B
    return None


def andar_em(z):
    return max(0, min(ANDARES - 1, int((z + 0.4) / PE_DIREITO)))


def no_poco(x, y):
    u = abs(x) - RECUO
    return POCO[0] <= u <= POCO[2] and POCO[1] <= y <= POCO[3]


class Mundo:
    def __init__(self):
        self.solidos = []
        self.celulas = {}
        self.grades = {}
        self.escadas = {t: Escada(t) for t in (TORRE_A, TORRE_B)}

    # ---------- colisão ----------
    def solido(self, x0, y0, z0, x1, y1, z1, opaco=True):
        x0, x1 = min(x0, x1), max(x0, x1)
        y0, y1 = min(y0, y1), max(y0, y1)
        caixa = (x0, y0, z0, x1, y1, z1, opaco)
        self.solidos.append(caixa)
        for i in range(int(x0 // CELULA), int(x1 // CELULA) + 1):
            for j in range(int(y0 // CELULA), int(y1 // CELULA) + 1):
                self.celulas.setdefault((i, j), []).append(caixa)

    def solido_redondo(self, cx, cy, raio, z0, z1, fatias=9):
        passo = 2 * raio / fatias
        for i in range(fatias):
            y = -raio + passo * i
            meio = math.sqrt(max(0.0, raio * raio - (y + passo / 2) ** 2))
            self.solido(cx - meio, cy + y, z0, cx + meio, cy + y + passo, z1)

    def _perto(self, x, y, raio):
        i0, i1 = int((x - raio) // CELULA), int((x + raio) // CELULA)
        j0, j1 = int((y - raio) // CELULA), int((y + raio) // CELULA)
        for i in range(i0, i1 + 1):
            for j in range(j0, j1 + 1):
                for c in self.celulas.get((i, j), ()):
                    if c[0] < x + raio and c[3] > x - raio and c[1] < y + raio and c[4] > y - raio:
                        yield c

    def bloqueado(self, x, y, z):
        if abs(x) > LIMITE_X - 0.5 or abs(y) > LIMITE_Y - 0.5:
            return True
        return any(c[5] > z + DEGRAU_MAXIMO and c[2] < z + ALTURA_CORPO
                   for c in self._perto(x, y, RAIO_CORPO))

    def altura_do_chao(self, x, y, z):
        return max((c[5] for c in self._perto(x, y, 0.2) if c[5] <= z + DEGRAU_MAXIMO),
                   default=0.0)

    def mover(self, x, y, z, dx, dy):
        """Anda em pedaços pequenos e desliza ao encostar na parede."""
        partes = max(1, math.ceil(max(abs(dx), abs(dy)) / 0.12))
        for _ in range(partes):
            if not self.bloqueado(x + dx / partes, y, z):
                x += dx / partes
            if not self.bloqueado(x, y + dy / partes, z):
                y += dy / partes
            z = max(z, self.altura_do_chao(x, y, z))
        return x, y, z

    def enxerga(self, a, b):
        """True se nada opaco estiver entre os pontos a e b."""
        distancia = math.dist(a, b)
        passos = max(1, int(distancia / 0.12))
        for i in range(1, passos):
            f = i / passos
            x, y, z = (a[k] + (b[k] - a[k]) * f for k in range(3))
            for c in self.celulas.get((int(x // CELULA), int(y // CELULA)), ()):
                if c[6] and c[0] <= x <= c[3] and c[1] <= y <= c[4] and c[2] <= z <= c[5]:
                    return False
        return True

    # ---------- caminhos do chefe ----------
    def nivel(self, x, y, z):
        """O térreo e o jardim formam um nível só; cada andar alto é outro."""
        torre, andar = torre_em(x, y), andar_em(z)
        return (0, 0) if torre is None or andar == 0 else (torre, andar)

    def grade(self, nivel):
        if nivel not in self.grades:
            self.grades[nivel] = Grade(self, nivel)
        return self.grades[nivel]

    def caminho(self, origem, destino):
        """Lista de pontos 3D ligando dois lugares, inclusive pelas escadas."""
        torre_o, torre_d = torre_em(*origem[:2]), torre_em(*destino[:2])
        poco_o, poco_d = no_poco(*origem[:2]), no_poco(*destino[:2])
        nivel_o, nivel_d = self.nivel(*origem), self.nivel(*destino)

        if not poco_o and not poco_d and nivel_o == nivel_d:
            return self.grade(nivel_o).rota(origem, destino)

        pontos, atual = [], origem
        mesma_torre = torre_o is not None and torre_o == torre_d
        if torre_o is not None and (poco_o or nivel_o != (0, 0) or mesma_torre):
            escada = self.escadas[torre_o]
            if poco_o:
                s0 = escada.projetar(origem)
            else:
                s0 = escada.entradas[nivel_o[1]]
                pontos += self.grade(nivel_o).rota(origem, escada.ponto(s0))
            if mesma_torre:
                s1 = escada.projetar(destino) if poco_d else escada.entradas[nivel_d[1]]
            else:
                s1 = 0.0
            pontos += escada.trecho(s0, s1)
            atual = escada.ponto(s1)
            if mesma_torre:
                if not poco_d:
                    pontos += self.grade(nivel_d).rota(atual, destino)
                return pontos

        if torre_d is not None and (poco_d or nivel_d != (0, 0)):
            escada = self.escadas[torre_d]
            pontos += self.grade((0, 0)).rota(atual, escada.ponto(0.0))
            s1 = escada.projetar(destino) if poco_d else escada.entradas[nivel_d[1]]
            pontos += escada.trecho(0.0, s1)
            if not poco_d:
                pontos += self.grade(nivel_d).rota(escada.ponto(s1), destino)
            return pontos
        return pontos + self.grade((0, 0)).rota(atual, destino)


class Escada:
    """A escada inteira de uma torre como uma linha só, do térreo ao 7º."""

    def __init__(self, torre):
        locais, marcas = [], []
        for andar in range(ANDARES):
            z, meio = z_andar(andar), z_andar(andar) + PE_DIREITO / 2
            marcas.append(len(locais))
            locais.append((22.1, 4.2, z))
            if andar < ANDARES - 1:
                topo = z + PE_DIREITO
                locais += [(21.28, 4.6, z), (21.28, 5.0, z), (21.28, 7.7, meio), (21.28, 8.4, meio),
                           (22.92, 8.4, meio), (22.92, 7.7, meio), (22.92, 5.0, topo), (22.92, 4.6, topo)]
        self.pontos = [(*para_mundo(torre, u, v), z) for u, v, z in locais]
        self.marcos = [0.0]
        for a, b in zip(self.pontos, self.pontos[1:]):
            self.marcos.append(self.marcos[-1] + math.dist(a, b))
        self.entradas = [self.marcos[i] for i in marcas]

    def ponto(self, s):
        for i in range(len(self.pontos) - 1):
            if s <= self.marcos[i + 1]:
                f = (s - self.marcos[i]) / (self.marcos[i + 1] - self.marcos[i])
                return tuple(a + (b - a) * f for a, b in zip(self.pontos[i], self.pontos[i + 1]))
        return self.pontos[-1]

    def projetar(self, p):
        melhor = (1e9, 0.0)
        for i, (a, b) in enumerate(zip(self.pontos, self.pontos[1:])):
            ab = [b[k] - a[k] for k in range(3)]
            tamanho2 = sum(c * c for c in ab)
            f = sum((p[k] - a[k]) * ab[k] for k in range(3)) / tamanho2
            f = max(0.0, min(1.0, f))
            d = math.dist(p, [a[k] + ab[k] * f for k in range(3)])
            melhor = min(melhor, (d, self.marcos[i] + f * math.sqrt(tamanho2)))
        return melhor[1]

    def trecho(self, s0, s1):
        meio = [p for p, m in zip(self.pontos, self.marcos) if min(s0, s1) < m < max(s0, s1)]
        return (meio if s1 >= s0 else meio[::-1]) + [self.ponto(s1)]


class Grade:
    """Quadriculado de um nível, usado para o chefe desviar dos móveis (A*)."""
    PASSO = 0.5

    def __init__(self, mundo, nivel):
        torre, andar = nivel
        self.z = z_andar(andar) if torre else 0.0
        if torre:
            xa, _ = para_mundo(torre, 0, 0)
            xb, _ = para_mundo(torre, LARGURA_TORRE, 0)
            self.x0, x1, self.y0, y1 = min(xa, xb), max(xa, xb), -MEIA_FRENTE, MEIA_FRENTE
        else:
            self.x0, x1, self.y0, y1 = -LIMITE_X + 1, LIMITE_X - 1, -LIMITE_Y + 1, LIMITE_Y - 1
        self.w, self.h = int((x1 - self.x0) / self.PASSO), int((y1 - self.y0) / self.PASSO)
        self.ocupado = bytearray(self.w * self.h)
        for c in mundo.solidos:
            if c[5] > self.z + DEGRAU_MAXIMO + Z_TERREO and c[2] < self.z + ALTURA_CORPO:
                self._marcar(c[0], c[1], c[3], c[4])
        for t in ((torre,) if torre else (TORRE_A, TORRE_B)):
            a, b = para_mundo(t, POCO[0], 0)[0], para_mundo(t, POCO[2], 0)[0]
            self._marcar(min(a, b), POCO[1] + 0.3, max(a, b), POCO[3])

    def _marcar(self, x0, y0, x1, y1):
        p, r = self.PASSO, RAIO_CORPO
        i0 = max(0, math.ceil((x0 - r - self.x0) / p - 0.5))
        i1 = min(self.w - 1, math.floor((x1 + r - self.x0) / p - 0.5))
        j0 = max(0, math.ceil((y0 - r - self.y0) / p - 0.5))
        j1 = min(self.h - 1, math.floor((y1 + r - self.y0) / p - 0.5))
        for j in range(j0, j1 + 1):
            for i in range(i0, i1 + 1):
                self.ocupado[j * self.w + i] = 1

    def livre(self, i, j):
        return 0 <= i < self.w and 0 <= j < self.h and not self.ocupado[j * self.w + i]

    def celula(self, p):
        """Célula livre mais próxima do ponto."""
        ci = int((p[0] - self.x0) / self.PASSO)
        cj = int((p[1] - self.y0) / self.PASSO)
        for raio in range(12):
            opcoes = [(i, j) for i in range(ci - raio, ci + raio + 1)
                      for j in range(cj - raio, cj + raio + 1)
                      if max(abs(i - ci), abs(j - cj)) == raio and self.livre(i, j)]
            if opcoes:
                return min(opcoes, key=lambda c: math.dist(self.centro(c), p[:2]))
        return None

    def centro(self, c):
        return self.x0 + (c[0] + 0.5) * self.PASSO, self.y0 + (c[1] + 0.5) * self.PASSO

    def _reto(self, a, b):
        passos = max(abs(a[0] - b[0]), abs(a[1] - b[1])) * 3
        for n in range(1, passos):
            f = n / passos
            if not self.livre(round(a[0] + (b[0] - a[0]) * f), round(a[1] + (b[1] - a[1]) * f)):
                return False
        return True

    def rota(self, origem, destino):
        """Pontos 3D até o destino; lista vazia se não houver caminho."""
        inicio, fim = self.celula(origem), self.celula(destino)
        if inicio is None or fim is None:
            return []
        fila, veio, custo = [(0.0, inicio)], {inicio: None}, {inicio: 0.0}
        fechados = set()
        while fila:
            _, atual = heapq.heappop(fila)
            if atual == fim:
                break
            if atual in fechados:
                continue
            fechados.add(atual)
            i, j = atual
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                viz = (i + di, j + dj)
                if not self.livre(*viz):
                    continue
                if di and dj and not (self.livre(i + di, j) and self.livre(i, j + dj)):
                    continue
                g = custo[atual] + (1.414 if di and dj else 1.0)
                if g < custo.get(viz, 1e9):
                    custo[viz], veio[viz] = g, atual
                    # O peso 1.4 acha o caminho bem mais rápido, quase sem piorar.
                    h = math.hypot(viz[0] - fim[0], viz[1] - fim[1])
                    heapq.heappush(fila, (g + 1.4 * h, viz))
        if fim not in veio:
            return []
        celulas = [fim]
        while veio[celulas[-1]] is not None:
            celulas.append(veio[celulas[-1]])
        celulas.reverse()
        # Tira os pontos desnecessários para o chefe andar em linha reta.
        limpo, i = [celulas[0]], 0
        while i < len(celulas) - 1:
            j = min(len(celulas) - 1, i + 24)
            while j > i + 1 and not self._reto(celulas[i], celulas[j]):
                j -= 1
            limpo.append(celulas[j])
            i = j
        return [(*self.centro(c), self.z) for c in limpo[1:] or limpo]
