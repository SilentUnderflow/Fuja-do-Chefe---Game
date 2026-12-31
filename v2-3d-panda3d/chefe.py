"""O chefe: chega de elevador, patrulha, vê você dormindo e persegue."""
import math
import random

from mundo import TORRE_A, TORRE_B, para_mundo, torre_em, z_andar

FORA, PATRULHA, PERSEGUE, PROCURA, SAINDO = "fora", "patrulha", "persegue", "procura", "saindo"

TEMPO_ATE_DIFICULDADE_MAXIMA = 240      # segundos
ALCANCE_VISAO = 17
TEMPO_PARA_PERCEBER = 0.45              # perdão para quem acorda no susto
TEMPO_ATE_DESISTIR = 5.0                # sem ver você durante a perseguição
DISTANCIA_PEGAR = 1.0
ALTURA_OLHOS = 1.6


def entre(facil, dificil, dificuldade):
    return facil + (dificil - facil) * dificuldade


def porta_elevador(torre, andar):
    return (*para_mundo(torre, 21.0, 1.2), z_andar(andar))


class Chefe:
    def __init__(self, mundo):
        self.mundo = mundo
        self.estado = FORA
        self.x, self.y, self.z = 0.0, 0.0, -50.0
        self.direcao, self.velocidade = 0.0, 0.0
        self.tempo_total, self.espera = 0.0, 14.0
        self.caminho, self.recalcular = [], 0.0
        self.paradas, self.parado = 0, 0.0
        self.desconfianca, self.sem_ver = 0.0, 0.0
        self.eventos = []       # avisos para o jogo: "chegou", "viu", "desistiu", "saiu"

    @property
    def dificuldade(self):
        return min(1.0, self.tempo_total / TEMPO_ATE_DIFICULDADE_MAXIMA)

    @property
    def presente(self):
        return self.estado != FORA

    @property
    def pos(self):
        return self.x, self.y, self.z

    def distancia(self, j):
        return math.dist(self.pos, (j.x, j.y, j.z))

    def ve(self, j):
        dx, dy = j.x - self.x, j.y - self.y
        d = math.hypot(dx, dy)
        if d > ALCANCE_VISAO or abs(j.z - self.z) > 2.2:
            return False
        r = math.radians(self.direcao)
        if d > 2 and (-math.sin(r) * dx + math.cos(r) * dy) / d < 0.3:
            return False
        altura = 1.0 if j.dormindo else 1.5
        return self.mundo.enxerga((self.x, self.y, self.z + ALTURA_OLHOS), (j.x, j.y, j.z + altura))

    def atualizar(self, dt, j):
        """Devolve True se pegou o jogador."""
        self.tempo_total += dt
        self.velocidade = 0.0
        if self.estado == FORA:
            # Dormir atrai o chefe: a espera corre mais rápido.
            self.espera -= dt * (1.7 if j.dormindo else 1.0)
            if self.espera <= 0:
                self._chegar(j)
            return False

        vendo = self.ve(j)
        if self.estado == PERSEGUE:
            return self._perseguir(dt, j, vendo)
        if vendo and j.dormindo:
            self.desconfianca += dt
            self._virar(j.x, j.y, dt)
            if self.desconfianca > TEMPO_PARA_PERCEBER:
                self._mudar(PERSEGUE)
                self.sem_ver = 0.0
                self.eventos.append("viu")
            return False
        self.desconfianca = max(0.0, self.desconfianca - dt)
        self._patrulhar(dt, j)
        return False

    def _mudar(self, estado):
        self.estado = estado
        self.caminho, self.recalcular, self.parado = [], 0.0, 0.0

    def _chegar(self, j):
        torre = torre_em(j.x, j.y)
        if torre is None:
            torre, andar = (TORRE_A if j.x < 0 else TORRE_B), 0
        else:
            andar = max(0, min(6, round((j.z - z_andar(0)) / 3.6)))
        self.x, self.y, self.z = porta_elevador(torre, andar)
        self.direcao = 90.0 * torre
        self.paradas = random.randint(3, 5)
        self.desconfianca = 0.0
        self._mudar(PATRULHA)
        self.parado = 1.2       # respira na porta, dando tempo de acordar
        self.eventos.append("chegou")

    def _sortear_parada(self, j):
        """Metade das paradas é perto de você; o resto é pelo andar."""
        nivel = self.mundo.nivel(*self.pos)
        if self.mundo.nivel(j.x, j.y, j.z) == nivel and random.random() < 0.5:
            alvo = j.x + random.uniform(-4, 4), j.y + random.uniform(-4, 4)
        elif nivel == (0, 0) and torre_em(j.x, j.y) is None:
            alvo = random.uniform(-18, 18), random.uniform(-26, 28)
        else:
            torre = torre_em(self.x, self.y) or (TORRE_A if self.x < 0 else TORRE_B)
            alvo = para_mundo(torre, random.uniform(1, 18), random.uniform(-12, 12))
        return (*alvo, self.z)

    def _patrulhar(self, dt, j):
        if self.parado > 0:
            self.parado -= dt
            self.direcao += math.sin(self.tempo_total * 2.2) * 55 * dt
            return
        if self.caminho:
            self._andar(dt, entre(1.9, 2.7, self.dificuldade))
            if not self.caminho:
                self.parado = random.uniform(0.6, 1.6)
                if self.estado == SAINDO:
                    self._sair()
            return
        if self.estado == SAINDO:
            self._sair()
            return
        self.paradas -= 1
        if self.paradas < 0:
            self._mudar(SAINDO)
            torre = torre_em(self.x, self.y) or (TORRE_A if self.x < 0 else TORRE_B)
            andar = self.mundo.nivel(*self.pos)[1]
            self.caminho = self.mundo.caminho(self.pos, porta_elevador(torre, andar))
        else:
            self.caminho = self.mundo.caminho(self.pos, self._sortear_parada(j))

    def _sair(self):
        self.estado = FORA
        self.z = -50.0
        self.espera = random.uniform(entre(14, 6, self.dificuldade), entre(26, 14, self.dificuldade))
        self.eventos.append("saiu")

    def _perseguir(self, dt, j, vendo):
        if self.distancia(j) < DISTANCIA_PEGAR:
            return True
        self.sem_ver = 0.0 if vendo else self.sem_ver + dt
        if self.sem_ver > TEMPO_ATE_DESISTIR:
            self._mudar(PROCURA)
            self.paradas = 2
            self.parado = 1.5
            self.eventos.append("desistiu")
            return False
        self.recalcular -= dt
        if self.recalcular <= 0:
            self.recalcular = 0.45
            self.caminho = self.mundo.caminho(self.pos, (j.x, j.y, j.z))
        velocidade = entre(4.4, 6.0, self.dificuldade)
        if vendo and self.distancia(j) < 2.2 and abs(j.z - self.z) < 0.6:
            self.caminho = [(j.x, j.y, j.z)]    # bote final
        self._andar(dt, velocidade)
        return False

    def _virar(self, x, y, dt, rapidez=9):
        alvo = math.degrees(math.atan2(-(x - self.x), y - self.y))
        dif = (alvo - self.direcao + 180) % 360 - 180
        self.direcao += dif * min(1, dt * rapidez)

    def _andar(self, dt, velocidade):
        resta = velocidade * dt
        self.velocidade = velocidade if self.caminho else 0.0
        while resta > 0 and self.caminho:
            alvo = self.caminho[0]
            d = math.dist(self.pos, alvo)
            if d > 0.05:
                self._virar(alvo[0], alvo[1], dt)
            if d <= resta:
                self.x, self.y, self.z = alvo
                self.caminho.pop(0)
                resta -= d
            else:
                f = resta / d
                self.x += (alvo[0] - self.x) * f
                self.y += (alvo[1] - self.y) * f
                self.z += (alvo[2] - self.z) * f
                resta = 0
