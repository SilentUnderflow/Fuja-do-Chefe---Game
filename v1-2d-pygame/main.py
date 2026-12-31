"""Fuja do Chefe: durma no trabalho sem ser pego.

ESPAÇO (segurar) = dormir | R = jogar de novo | ESC = sair
"""
import json
from pathlib import Path

import pygame

from broncas import sortear_bronca, sortear_desmaio
from cenario import ALTURA, LARGURA, criar_fundo, desenhar_escritorio
from chefe import Chefe
from jogador import Jogador

ARQUIVO_RECORDE = Path(__file__).with_name("recorde.json")
INICIO, JOGANDO, FIM = "inicio", "jogando", "fim"

ESCURO = (35, 32, 40)
CLARO = (250, 248, 240)
AMARELO = (255, 214, 92)


def ler_recorde():
    try:
        return int(json.loads(ARQUIVO_RECORDE.read_text(encoding="utf-8"))["recorde"])
    except (OSError, ValueError, KeyError, TypeError):
        return 0


def salvar_recorde(pontos):
    try:
        ARQUIVO_RECORDE.write_text(json.dumps({"recorde": pontos}), encoding="utf-8")
    except OSError as erro:
        print(f"Não consegui salvar o recorde: {erro}")


class Jogo:
    def __init__(self):
        self.fundo = criar_fundo()
        self.fontes = {n: pygame.font.Font(None, n) for n in (24, 30, 38, 76)}
        self.recorde = ler_recorde()
        self.tempo = 0.0
        self.reiniciar()
        self.fase = INICIO

    def reiniciar(self):
        self.jogador = Jogador()
        self.chefe = Chefe()
        self.fase = JOGANDO
        self.mensagem = ""
        self.pego = False
        self.novo_recorde = False

    def tecla(self, tecla):
        if self.fase == INICIO and tecla == pygame.K_SPACE:
            self.reiniciar()
        elif self.fase == FIM and tecla == pygame.K_r:
            self.reiniciar()

    def atualizar(self, dt, espaco):
        self.tempo += dt
        if self.fase != JOGANDO:
            return
        self.chefe.atualizar(dt)
        self.jogador.atualizar(dt, espaco, self.chefe.dificuldade)
        if self.jogador.dormindo and self.chefe.flagrando:
            self.pego = True
            self.terminar(sortear_bronca())
        elif self.jogador.desmaiou:
            self.jogador.dormindo = True
            self.terminar(sortear_desmaio())

    def terminar(self, mensagem):
        self.fase = FIM
        self.mensagem = mensagem
        pontos = int(self.jogador.pontos)
        if pontos > self.recorde:
            self.recorde = pontos
            self.novo_recorde = True
            salvar_recorde(pontos)

    # ---------- desenho ----------
    def texto(self, tela, texto, tamanho, cor, **posicao):
        imagem = self.fontes[tamanho].render(texto, True, cor)
        tela.blit(imagem, imagem.get_rect(**posicao))

    def painel(self, tela, rect):
        s = pygame.Surface(rect[2:], pygame.SRCALPHA)
        pygame.draw.rect(s, (*ESCURO, 225), s.get_rect(), border_radius=14)
        tela.blit(s, rect[:2])

    def desenhar(self, tela):
        j = self.jogador
        desenhar_escritorio(tela, self.fundo, self.chefe.estado, j.dormindo, j.sono,
                            self.tempo, self.pego)
        self.desenhar_placar(tela)
        if self.fase == INICIO:
            self.desenhar_inicio(tela)
        elif self.fase == FIM:
            self.desenhar_fim(tela)

    def desenhar_placar(self, tela):
        j = self.jogador
        self.painel(tela, (12, 10, 936, 44))
        self.texto(tela, f"Pontos: {int(j.pontos)}", 30, CLARO, midleft=(30, 32))
        if j.dormindo and self.fase == JOGANDO:
            self.texto(tela, f"x{j.multiplicador}", 38, AMARELO, midleft=(200, 32))
        self.texto(tela, "Sono", 30, CLARO, midright=(385, 32))
        barra = pygame.Rect(396, 21, 250, 22)
        pygame.draw.rect(tela, (80, 76, 90), barra, border_radius=8)
        cor = (104, 196, 120) if j.sono < 50 else AMARELO if j.sono < 75 else (230, 80, 70)
        cheio = barra.copy()
        cheio.width = int(barra.width * j.sono / 100)
        if cheio.width > 0:
            pygame.draw.rect(tela, cor, cheio, border_radius=8)
        pygame.draw.rect(tela, CLARO, barra, 2, border_radius=8)
        self.texto(tela, f"Recorde: {self.recorde}", 30, CLARO, midright=(930, 32))

    def desenhar_inicio(self, tela):
        self.painel(tela, (180, 185, 600, 250))
        self.texto(tela, "FUJA DO CHEFE", 76, AMARELO, center=(480, 235))
        linhas = ("Segure ESPAÇO para dormir e ganhar pontos.",
                  "A maçaneta mexeu? SOLTE e finja que trabalha!",
                  "Se a barra de sono encher, você desmaia.")
        for i, linha in enumerate(linhas):
            self.texto(tela, linha, 30, CLARO, center=(480, 292 + i * 32))
        self.texto(tela, "Aperte ESPAÇO para começar", 30, AMARELO, center=(480, 404))

    def desenhar_fim(self, tela):
        if self.pego:
            balao = pygame.Rect(75, 72, 655, 76)
            pygame.draw.polygon(tela, ESCURO, ((680, 140), (724, 140), (768, 214)))
            pygame.draw.rect(tela, ESCURO, balao.inflate(6, 6), border_radius=20)
            pygame.draw.rect(tela, CLARO, balao, border_radius=18)
            pygame.draw.polygon(tela, CLARO, ((686, 142), (718, 142), (758, 202)))
            self.texto(tela, self.mensagem, 30, ESCURO, center=balao.center)
        else:
            self.painel(tela, (130, 72, 700, 76))
            self.texto(tela, self.mensagem, 30, CLARO, center=(480, 110))
        self.painel(tela, (230, 460, 500, 124))
        titulo = "PEGO NO FLAGRA!" if self.pego else "APAGOU DE SONO!"
        self.texto(tela, titulo, 38, AMARELO, center=(480, 487))
        resultado = f"Você fez {int(self.jogador.pontos)} pontos"
        if self.novo_recorde:
            resultado += " - NOVO RECORDE!"
        self.texto(tela, resultado, 30, CLARO, center=(480, 523))
        self.texto(tela, "R = jogar de novo     ESC = sair", 24, CLARO, center=(480, 559))


def main():
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA), pygame.SCALED | pygame.RESIZABLE)
    pygame.display.set_caption("Fuja do Chefe")
    relogio = pygame.time.Clock()
    jogo = Jogo()
    rodando = True
    while rodando:
        dt = min(relogio.tick(60) / 1000, 0.05)
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    rodando = False
                else:
                    jogo.tecla(evento.key)
        jogo.atualizar(dt, pygame.key.get_pressed()[pygame.K_SPACE])
        jogo.desenhar(tela)
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
