"""O chefe: uma máquina de estados com três situações."""
import random

LONGE = "longe"
AVISO = "aviso"
OLHANDO = "olhando"

TEMPO_ATE_DIFICULDADE_MAXIMA = 50   # segundos
CHANCE_ALARME_FALSO = 0.25
TOLERANCIA = 0.12                   # segundos de perdão quando a porta abre


def entre(facil, dificil, dificuldade):
    """Interpola do valor fácil ao difícil (dificuldade vai de 0 a 1)."""
    return facil + (dificil - facil) * dificuldade


class Chefe:
    def __init__(self):
        self.estado = LONGE
        self.tempo_no_estado = 0.0
        self.duracao = 3.0
        self.tempo_total = 0.0

    @property
    def dificuldade(self):
        return min(1.0, self.tempo_total / TEMPO_ATE_DIFICULDADE_MAXIMA)

    @property
    def flagrando(self):
        return self.estado == OLHANDO and self.tempo_no_estado > TOLERANCIA

    def atualizar(self, dt):
        self.tempo_total += dt
        self.tempo_no_estado += dt
        if self.tempo_no_estado < self.duracao:
            return
        if self.estado == LONGE:
            self._mudar(AVISO)
        elif self.estado == AVISO and random.random() > CHANCE_ALARME_FALSO:
            self._mudar(OLHANDO)
        else:
            self._mudar(LONGE)

    def _mudar(self, estado):
        d = self.dificuldade
        self.estado = estado
        self.tempo_no_estado = 0.0
        if estado == LONGE:
            self.duracao = random.uniform(entre(2.2, 1.0, d), entre(5.0, 3.0, d))
        elif estado == AVISO:
            self.duracao = entre(1.0, 0.28, d) * random.uniform(0.9, 1.1)
        else:
            self.duracao = random.uniform(1.0, 2.2)
