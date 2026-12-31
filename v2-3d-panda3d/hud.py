"""Tudo que aparece por cima do 3D: placar, avisos, menus e pálpebras."""
import math

from direct.gui.DirectGui import DirectFrame
from direct.gui.OnscreenText import OnscreenText
from panda3d.core import TextNode

ESCURO = (0.13, 0.12, 0.16, 0.82)
CLARO = (0.98, 0.97, 0.94, 1)
AMARELO = (1, 0.84, 0.36, 1)
VERMELHO = (0.93, 0.3, 0.26, 1)
VERDE = (0.45, 0.8, 0.5, 1)

AJUDA = ("WASD anda   |   SHIFT corre   |   mouse olha\n"
         "Segure ESPAÇO para dormir   |   E usa o elevador")


class Hud:
    def __init__(self, base, fonte):
        self.base, self.fonte = base, fonte
        self.palpebras = [DirectFrame(parent=base.render2d, frameColor=(0.03, 0.02, 0.05, 0.96),
                                      frameSize=(-1, 1, 0, 1.2)) for _ in range(2)]
        self.fechado = 0.0
        self.preto = DirectFrame(parent=base.render2d, frameColor=(0, 0, 0, 1), frameSize=(-1, 1, -1, 1))
        self.preto.setTransparency(True)
        self.preto.hide()

        esq, dir_, meio = base.a2dTopLeft, base.a2dTopRight, base.a2dTopCenter
        self._quadro(esq, (0.03, 0.85, -0.25, -0.03))
        self.pontos = self._texto(esq, 0.07, -0.115, 0.07, CLARO, TextNode.ALeft)
        self.multi = self._texto(esq, 0.8, -0.115, 0.07, AMARELO, TextNode.ARight)
        self.lugares = self._texto(esq, 0.07, -0.205, 0.045, CLARO, TextNode.ALeft)
        self._quadro(dir_, (-0.85, -0.03, -0.25, -0.03))
        self._texto(dir_, -0.81, -0.11, 0.05, CLARO, TextNode.ALeft).setText("Sono")
        self._quadro(dir_, (-0.62, -0.07, -0.125, -0.065), (0.32, 0.3, 0.36, 1))
        self.barra = self._quadro(dir_, (0, 0.55, -0.125, -0.065), CLARO)
        self.barra.setX(-0.62)
        self.recorde = self._texto(dir_, -0.07, -0.205, 0.045, CLARO, TextNode.ARight)
        self._quadro(meio, (-0.42, 0.42, -0.19, -0.03))
        self.local = self._texto(meio, 0, -0.1, 0.05, CLARO, sombra=True)
        self.alerta = self._texto(meio, 0, -0.33, 0.085, VERMELHO, sombra=True)
        self.dica = self._texto(base.a2dBottomCenter, 0, 0.2, 0.055, AMARELO, sombra=True)
        self.aviso = self._texto(base.aspect2d, 0, 0.36, 0.06, AMARELO, sombra=True)
        self.tempo_aviso = 0.0
        self.mira = self._texto(base.aspect2d, 0, -0.012, 0.04, (1, 1, 1, 0.7))
        self.mira.setText("·")

        self.painel = self._quadro(base.aspect2d, (-0.95, 0.95, -0.62, 0.62), (0.13, 0.12, 0.16, 0.9))
        self.titulo = self._texto(self.painel, 0, 0.42, 0.14, AMARELO)
        self.corpo = self._texto(self.painel, 0, 0.26, 0.056, CLARO)
        self.rodape = self._texto(self.painel, 0, -0.53, 0.06, AMARELO)
        self.painel.hide()

    def _quadro(self, pai, tamanho, cor=ESCURO):
        return DirectFrame(parent=pai, frameColor=cor, frameSize=tamanho)

    def _texto(self, pai, x, y, tamanho, cor, alinhar=TextNode.ACenter, sombra=False):
        return OnscreenText(parent=pai, pos=(x, y), scale=tamanho, fg=cor, align=alinhar, font=self.fonte,
                            shadow=(0, 0, 0, 0.8) if sombra else (0, 0, 0, 0), mayChange=True, text="")

    def mostrar_painel(self, titulo, corpo, rodape):
        self.titulo.setText(titulo)
        self.corpo.setText(corpo)
        self.rodape.setText(rodape)
        self.painel.show()

    def avisar(self, texto, segundos=3.0):
        self.aviso.setText(texto)
        self.tempo_aviso = segundos

    def escurecer(self, forca):
        if forca <= 0:
            self.preto.hide()
        else:
            self.preto.show()
            self.preto.setAlphaScale(min(1, forca))

    def atualizar(self, dt, t, jogador, recorde, sonecas, local, alerta, dica):
        self.pontos.setText(f"{int(jogador.pontos)} pontos")
        bonus = jogador.lugar.bonus if jogador.lugar else 1
        self.multi.setText(f"x{jogador.multiplicador * bonus}" if jogador.dormindo else "")
        achados = sum(s.descoberto for s in sonecas)
        self.lugares.setText(f"Lugares de soneca: {achados}/{len(sonecas)}")
        self.recorde.setText(f"Recorde: {recorde}")
        sono = jogador.sono / 100
        self.barra.setScale(max(0.001, sono), 1, 1)
        self.barra["frameColor"] = VERDE if sono < 0.5 else AMARELO if sono < 0.75 else VERMELHO
        self.local.setText(local)
        self.alerta.setText(alerta)
        self.alerta.setAlphaScale(0.75 + 0.25 * math.sin(t * 10))
        self.dica.setText(dica)
        self.tempo_aviso -= dt
        if self.tempo_aviso <= 0:
            self.aviso.setText("")
        # Dormindo, sobra só uma fresta para espiar.
        if jogador.dormindo:
            alvo = 0.74
        else:                       # com muito sono, os olhos pesam sozinhos
            alvo = max(0.0, sono - 0.7) * (0.7 + 0.5 * math.sin(t * 1.7))
        self.fechado += (alvo - self.fechado) * min(1, dt * 7)
        self.palpebras[0].setZ(1.0 - self.fechado)
        self.palpebras[1].setZ(-2.2 + self.fechado)
