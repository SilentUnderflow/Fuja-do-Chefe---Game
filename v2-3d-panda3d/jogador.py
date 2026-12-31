"""O funcionário: andar, correr, dormir, pontos e barra de sono."""
import math

VEL_ANDAR, VEL_CORRER = 3.8, 6.4
SONO_INICIAL, SONO_MAXIMO = 35, 100
RECUPERA_POR_SEGUNDO = 9
PONTOS_POR_SEGUNDO = 10
PREMIO_LUGAR_NOVO = 100
MULTIPLICADOR_MAXIMO = 5
ALCANCE_SONECA = 1.6        # distância máxima até o lugar de dormir


class Jogador:
    def __init__(self, x, y, z, direcao=0.0):
        self.x, self.y, self.z = x, y, z
        self.direcao, self.inclinacao = direcao, 0.0
        self.queda = 0.0
        self.sono, self.pontos = SONO_INICIAL, 0.0
        self.dormindo, self.tempo_cochilo = False, 0.0
        self.velocidade = 0.0
        self.lugar = None           # Soneca ao alcance, se houver

    @property
    def multiplicador(self):
        return min(MULTIPLICADOR_MAXIMO, 1 + int(self.tempo_cochilo / 1.5))

    @property
    def desmaiou(self):
        return self.sono >= SONO_MAXIMO

    def achar_lugar(self, sonecas):
        perto = [(math.dist((self.x, self.y, self.z), (s.x, s.y, s.z)), i)
                 for i, s in enumerate(sonecas) if abs(s.z - self.z) < 1.2]
        distancia, i = min(perto, default=(99, 0))
        self.lugar = sonecas[i] if distancia < ALCANCE_SONECA else None

    def atualizar(self, dt, mundo, frente, lado, correr, quer_dormir, dificuldade):
        """Devolve o lugar se ele acabou de ser descoberto."""
        self.dormindo = quer_dormir
        self.velocidade = 0.0
        if not quer_dormir and (frente or lado):
            vel = VEL_CORRER if correr else VEL_ANDAR
            if self.sono > 75:
                vel *= 0.85         # pernas pesadas de sono
            n = math.hypot(frente, lado)
            r = math.radians(self.direcao)
            dx = (-math.sin(r) * frente + math.cos(r) * lado) / n * vel * dt
            dy = (math.cos(r) * frente + math.sin(r) * lado) / n * vel * dt
            self.x, self.y, self.z = mundo.mover(self.x, self.y, self.z, dx, dy)
            self.velocidade = vel
        self._cair(dt, mundo)

        if not quer_dormir:
            self.tempo_cochilo = 0.0
            cansaco = (0.8 + 0.7 * dificuldade) * (1.9 if self.velocidade > 5 else 1)
            self.sono = min(SONO_MAXIMO, self.sono + cansaco * dt)
            return None
        self.tempo_cochilo += dt
        self.sono = max(0, self.sono - RECUPERA_POR_SEGUNDO * dt)
        bonus = self.lugar.bonus if self.lugar else 1
        self.pontos += PONTOS_POR_SEGUNDO * self.multiplicador * bonus * dt
        if self.lugar and not self.lugar.descoberto and self.tempo_cochilo > 1:
            self.lugar.descoberto = True
            self.pontos += PREMIO_LUGAR_NOVO * bonus
            return self.lugar
        return None

    def _cair(self, dt, mundo):
        chao = mundo.altura_do_chao(self.x, self.y, self.z)
        if self.z > chao + 0.02:
            self.queda = min(20, self.queda + 14 * dt)
            self.z = max(chao, self.z - max(self.queda, 1.5) * dt)
        else:
            self.z, self.queda = chao, 0.0
