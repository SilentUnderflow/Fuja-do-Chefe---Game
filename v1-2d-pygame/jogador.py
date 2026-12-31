"""O funcionário: dormir, acordar, pontos e barra de sono."""

SONO_INICIAL = 45
SONO_MAXIMO = 100
RECUPERA_POR_SEGUNDO = 24   # quanto o sono cai enquanto dorme
PONTOS_POR_SEGUNDO = 10
MULTIPLICADOR_MAXIMO = 5


class Jogador:
    def __init__(self):
        self.sono = SONO_INICIAL
        self.pontos = 0.0
        self.dormindo = False
        self.tempo_cochilo = 0.0

    @property
    def multiplicador(self):
        """Sobe 1 a cada segundo de cochilo sem interrupção."""
        return min(MULTIPLICADOR_MAXIMO, 1 + int(self.tempo_cochilo))

    @property
    def desmaiou(self):
        return self.sono >= SONO_MAXIMO

    def atualizar(self, dt, quer_dormir, dificuldade):
        self.dormindo = quer_dormir
        if quer_dormir:
            self.tempo_cochilo += dt
            self.sono = max(0, self.sono - RECUPERA_POR_SEGUNDO * dt)
            self.pontos += PONTOS_POR_SEGUNDO * self.multiplicador * dt
        else:
            self.tempo_cochilo = 0.0
            # Trabalhar cansa cada vez mais conforme a dificuldade sobe.
            self.sono = min(SONO_MAXIMO, self.sono + (9 + 6 * dificuldade) * dt)
