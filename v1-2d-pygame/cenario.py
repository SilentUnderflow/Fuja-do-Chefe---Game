"""Tudo que é desenhado no escritório, só com formas do Pygame."""
import math
import time

import pygame
from pygame import draw

from chefe import AVISO, OLHANDO

LARGURA, ALTURA = 960, 600
CHAO_Y = 420
PORTA = pygame.Rect(745, 165, 130, 255)

PELE = (240, 194, 158)
PELE_CHEFE = (232, 160, 135)
CABELO = (74, 48, 36)
CAMISA = (84, 142, 200)
MADEIRA = (164, 108, 66)
MADEIRA_ESCURA = (122, 77, 46)
PRETO = (35, 32, 40)
BRANCO = (250, 248, 240)


def sombra(tela, rect, alfa=60):
    s = pygame.Surface(rect[2:], pygame.SRCALPHA)
    draw.ellipse(s, (0, 0, 0, alfa), s.get_rect())
    tela.blit(s, rect[:2])


def criar_fundo():
    """Desenha uma única vez as partes do cenário que não se mexem."""
    f = pygame.Surface((LARGURA, ALTURA))

    # Parede com faixas e lambri
    f.fill((226, 213, 184))
    for x in range(0, LARGURA, 60):
        draw.rect(f, (220, 206, 175), (x, 0, 30, CHAO_Y))
    draw.rect(f, (178, 190, 168), (0, 330, LARGURA, 90))
    draw.rect(f, (148, 162, 140), (0, 326, LARGURA, 7))
    for x in range(20, LARGURA, 80):
        draw.rect(f, (160, 174, 151), (x, 345, 60, 55), 2)
    draw.rect(f, (112, 88, 68), (0, CHAO_Y - 12, LARGURA, 12))

    # Piso de madeira em perspectiva
    draw.rect(f, (190, 144, 100), (0, CHAO_Y, LARGURA, ALTURA - CHAO_Y))
    for x in range(-900, 1900, 90):
        topo = LARGURA / 2 + (x - LARGURA / 2) * 0.55
        draw.line(f, (164, 120, 80), (topo, CHAO_Y), (x, ALTURA), 2)
    for y in (440, 470, 512, 565):
        draw.line(f, (174, 129, 88), (0, y), (LARGURA, y), 1)

    # Tapete
    draw.ellipse(f, (128, 58, 62), (170, 490, 500, 95))
    draw.ellipse(f, (190, 130, 90), (188, 497, 464, 81), 3)

    # Janela com a cidade (as nuvens são animadas à parte)
    draw.rect(f, (108, 78, 56), (52, 82, 196, 176))
    draw.rect(f, (150, 206, 236), (62, 92, 176, 156))
    for x, h, cor in ((62, 60, (112, 134, 158)), (96, 95, (92, 114, 140)),
                      (134, 48, (120, 142, 164)), (166, 110, (84, 104, 130)),
                      (204, 72, (106, 128, 152))):
        draw.rect(f, cor, (x, 248 - h, 34, h))
        for wy in range(248 - h + 8, 242, 14):
            for wx in (x + 7, x + 20):
                draw.rect(f, (248, 226, 150), (wx, wy, 6, 7))

    # Quadro motivacional
    draw.rect(f, PRETO, (300, 70, 124, 92))
    draw.rect(f, (70, 110, 140), (307, 77, 110, 62))
    draw.polygon(f, (230, 236, 240), ((320, 139), (358, 88), (396, 139)))
    draw.polygon(f, (160, 180, 195), ((358, 88), (396, 139), (364, 139)))
    fonte = pygame.font.Font(None, 20)
    t = fonte.render("PRODUZA!", True, BRANCO)
    f.blit(t, t.get_rect(center=(362, 151)))

    # Mural com bilhetes
    draw.rect(f, MADEIRA_ESCURA, (548, 82, 150, 104))
    draw.rect(f, (202, 160, 108), (555, 89, 136, 90))
    for x, y, cor in ((564, 97, (255, 232, 120)), (606, 104, (250, 166, 170)),
                      (650, 96, (170, 220, 180)), (580, 138, (180, 210, 245)),
                      (634, 140, (255, 232, 120))):
        draw.rect(f, cor, (x, y, 30, 30))
        for i in range(3):
            draw.line(f, (120, 110, 100), (x + 5, y + 10 + i * 6), (x + 24, y + 10 + i * 6))
        draw.circle(f, (210, 60, 60), (x + 15, y + 3), 3)

    # Arquivo de aço com caixa em cima
    sombra(f, (28, 452, 130, 26))
    draw.rect(f, (190, 146, 94), (52, 262, 70, 42))
    draw.rect(f, (220, 190, 140), (80, 262, 14, 42))
    draw.rect(f, (124, 136, 148), (38, 304, 100, 162), border_radius=4)
    for y in (312, 363, 414):
        draw.rect(f, (148, 160, 172), (46, y, 84, 45), border_radius=3)
        draw.rect(f, (84, 94, 104), (74, y + 22, 28, 6), border_radius=3)
        draw.rect(f, BRANCO, (76, y + 8, 24, 9))

    # Bebedouro
    sombra(f, (632, 448, 90, 22))
    draw.rect(f, (222, 228, 232), (648, 340, 58, 118), border_radius=5)
    draw.rect(f, (180, 190, 198), (656, 372, 42, 28), border_radius=3)
    draw.rect(f, (60, 130, 220), (662, 366, 9, 11))
    draw.rect(f, (220, 80, 70), (683, 366, 9, 11))
    draw.rect(f, (140, 198, 232), (653, 262, 48, 70), border_radius=12)
    draw.rect(f, (190, 226, 246), (660, 270, 8, 48), border_radius=4)
    draw.rect(f, (120, 176, 212), (665, 328, 24, 14))

    # Vaso de planta ao lado da porta
    sombra(f, (880, 470, 82, 20))
    for dx, dy in ((-34, -58), (-20, -88), (2, -102), (24, -84), (34, -52)):
        ponta = (920 + dx, 432 + dy)
        draw.line(f, (52, 110, 62), (920, 438), ponta, 5)
        draw.ellipse(f, (74, 148, 82), (ponta[0] - 15, ponta[1] - 13, 30, 34))
        draw.line(f, (52, 110, 62), (ponta[0], ponta[1] - 9), (ponta[0], ponta[1] + 18), 2)
    draw.polygon(f, (190, 96, 62), ((894, 432), (946, 432), (938, 482), (902, 482)))
    draw.rect(f, (210, 116, 78), (890, 426, 60, 12), border_radius=3)

    # Batente da porta
    draw.rect(f, (98, 66, 44), PORTA.inflate(24, 12).move(0, -6))
    return f


def desenhar_nuvens(tela, t):
    tela.set_clip((62, 92, 176, 70))
    for i, y in enumerate((106, 128)):
        x = 40 + (t * (9 + i * 5) + i * 120) % 240
        for dx, dy, r in ((0, 4, 9), (12, 0, 12), (26, 4, 9)):
            draw.circle(tela, BRANCO, (x + dx, y + dy), r)
    tela.set_clip(None)
    draw.rect(tela, (108, 78, 56), (146, 92, 8, 156))
    draw.rect(tela, (108, 78, 56), (62, 164, 176, 7))
    draw.rect(tela, (132, 98, 72), (44, 254, 212, 10))


def desenhar_relogio(tela):
    cx, cy = 486, 108
    draw.circle(tela, PRETO, (cx, cy), 32)
    draw.circle(tela, BRANCO, (cx, cy), 27)
    for h in range(12):
        a = math.radians(h * 30)
        draw.circle(tela, PRETO, (cx + 22 * math.sin(a), cy - 22 * math.cos(a)), 2)
    agora = time.localtime()
    ponteiros = ((agora.tm_hour % 12 * 30 + agora.tm_min / 2, 12, 4, PRETO),
                 (agora.tm_min * 6, 18, 3, PRETO),
                 (agora.tm_sec * 6, 20, 1, (210, 50, 50)))
    for graus, tamanho, grossura, cor in ponteiros:
        a = math.radians(graus)
        draw.line(tela, cor, (cx, cy),
                  (cx + tamanho * math.sin(a), cy - tamanho * math.cos(a)), grossura)


def desenhar_porta(tela, estado, t, bravo):
    if estado == OLHANDO or bravo:
        # Corredor escuro, com o chefe parado na entrada
        draw.rect(tela, (62, 56, 72), PORTA)
        draw.polygon(tela, (92, 82, 96), ((745, 420), (875, 420), (852, 385), (768, 385)))
        tela.set_clip(PORTA)
        desenhar_chefe(tela, 800, bravo, t)
        tela.set_clip(None)
        draw.polygon(tela, (142, 92, 58), ((875, 165), (849, 178), (849, 432), (875, 420)))
        draw.circle(tela, (232, 192, 84), (855, 308), 5)
        return

    tremor = math.sin(t * 55) * 2 if estado == AVISO else 0
    p = PORTA.move(tremor, 0)
    draw.rect(tela, (150, 98, 62), p)
    for r in ((15, 128, 100, 48), (15, 190, 100, 52)):
        draw.rect(tela, (126, 80, 50), (p.x + r[0], p.y + r[1], r[2], r[3]), 3)
    draw.rect(tela, (190, 214, 218), (p.x + 20, p.y + 22, 90, 88))
    if estado == AVISO:
        # Silhueta atrás do vidro
        draw.circle(tela, (92, 100, 112), (p.x + 65, p.y + 62), 21)
        draw.rect(tela, (92, 100, 112), (p.x + 34, p.y + 82, 62, 28), border_top_left_radius=16,
                  border_top_right_radius=16)
    draw.rect(tela, (98, 66, 44), (p.x + 20, p.y + 22, 90, 88), 4)
    placa = pygame.Rect(p.x + 36, p.y + 28, 58, 17)
    draw.rect(tela, (232, 192, 84), placa, border_radius=3)
    texto = pygame.font.Font(None, 19).render("CHEFE", True, PRETO)
    tela.blit(texto, texto.get_rect(center=placa.center))
    giro = math.sin(t * 38) * 8 if estado == AVISO else 0
    draw.circle(tela, (232, 192, 84), (p.x + 16, p.y + 150), 8)
    draw.line(tela, (190, 146, 50), (p.x + 16, p.y + 150), (p.x + 34, p.y + 150 + giro), 6)
    if estado == AVISO:
        alerta = pygame.font.Font(None, 72).render("!", True, (222, 52, 46))
        tela.blit(alerta, alerta.get_rect(center=(PORTA.centerx, 120 + math.sin(t * 18) * 5)))


def desenhar_chefe(tela, x, bravo, t):
    x += math.sin(t * 50) * 2 if bravo else 0
    rosto = (226, 92, 78) if bravo else PELE_CHEFE
    draw.rect(tela, (44, 46, 62), (x - 30, 372, 24, 50))
    draw.rect(tela, (44, 46, 62), (x + 6, 372, 24, 50))
    draw.ellipse(tela, (58, 62, 84), (x - 46, 268, 92, 126))
    draw.polygon(tela, BRANCO, ((x - 15, 270), (x + 15, 270), (x, 318)))
    draw.polygon(tela, (196, 44, 48), ((x - 5, 275), (x + 5, 275), (x + 8, 316), (x, 328), (x - 8, 316)))
    # Mãos na cintura
    for lado in (-1, 1):
        draw.lines(tela, (46, 50, 70), False,
                   ((x + lado * 36, 292), (x + lado * 50, 322), (x + lado * 32, 344)), 13)
        draw.circle(tela, rosto, (x + lado * 32, 344), 8)
    # Cabeça careca
    draw.circle(tela, rosto, (x, 240), 34)
    draw.circle(tela, (92, 84, 82), (x - 33, 244), 8)
    draw.circle(tela, (92, 84, 82), (x + 33, 244), 8)
    draw.ellipse(tela, (250, 214, 196), (x + 4, 211, 16, 8))
    for lado in (-1, 1):
        draw.circle(tela, BRANCO, (x + lado * 12, 238), 8)
        draw.circle(tela, PRETO, (x + lado * 12 - 4, 240), 3)
        draw.line(tela, PRETO, (x + lado * 4, 232), (x + lado * 21, 224), 5)
    draw.ellipse(tela, (92, 60, 48), (x - 19, 250, 38, 11))
    if bravo:
        draw.ellipse(tela, (90, 24, 28), (x - 10, 259, 20, 13))
        for lado in (-1, 1):
            for i in range(3):
                fase = (t * 45 + i * 14) % 42
                draw.circle(tela, (236, 236, 236), (x + lado * (40 + fase * 0.3), 236 - fase), 4 + i)


def desenhar_funcionario(tela, dormindo, sono, t):
    x = 400
    # Encosto da cadeira
    draw.rect(tela, (52, 56, 70), (x - 54, 262, 108, 150), border_radius=20)
    draw.rect(tela, (74, 80, 98), (x - 45, 271, 90, 120), border_radius=16)

    if dormindo:
        respira = math.sin(t * 3) * 3
        draw.ellipse(tela, CAMISA, (x - 60, 332 - respira, 120, 96 + respira))
        draw.line(tela, CAMISA, (x - 54, 392), (x + 44, 400), 26)
        cy = 366 - respira
        draw.circle(tela, PELE, (x, cy), 35)
        draw.circle(tela, CABELO, (x, cy - 10), 34, draw_top_left=True, draw_top_right=True)
        for lado in (-1, 1):
            draw.arc(tela, PRETO, (x + lado * 14 - 8, cy - 4, 16, 12), math.pi, 2 * math.pi, 3)
        raio = 5 + abs(math.sin(t * 2)) * 9
        draw.ellipse(tela, (130, 60, 60), (x - 6, cy + 14, 12, 9))
        draw.circle(tela, (176, 220, 244), (x + 12 + raio, cy + 12), raio)
        draw.circle(tela, BRANCO, (x + 9 + raio, cy + 9), 2)
        for i in range(3):
            fase = (t * 0.6 + i / 3) % 1
            z = pygame.font.Font(None, int(26 + fase * 32)).render("Z", True, (78, 92, 158))
            z.set_alpha(int(255 * (1 - fase)))
            tela.blit(z, (x + 36 + fase * 44 + math.sin(t * 3 + i) * 5, 320 - fase * 110))
        return

    draw.rect(tela, CAMISA, (x - 48, 332, 96, 90), border_radius=26)
    draw.polygon(tela, BRANCO, ((x - 16, 332), (x + 16, 332), (x, 350)))
    draw.polygon(tela, (220, 150, 50), ((x - 5, 344), (x + 5, 344), (x + 7, 388), (x - 7, 388)))
    draw.rect(tela, PELE, (x - 10, 318, 20, 20))
    draw.circle(tela, PELE, (x, 292), 35)
    draw.circle(tela, CABELO, (x, 282), 35, draw_top_left=True, draw_top_right=True)
    draw.circle(tela, PELE, (x - 35, 296), 7)
    draw.circle(tela, PELE, (x + 35, 296), 7)
    cansado = sono > 65
    for lado in (-1, 1):
        ox = x + lado * 13
        draw.circle(tela, BRANCO, (ox, 296), 8)
        draw.circle(tela, PRETO, (ox + math.sin(t * 2) * 3, 298), 4)
        if cansado:
            draw.rect(tela, (214, 164, 132), (ox - 9, 286, 18, 10))
            draw.arc(tela, (150, 100, 130), (ox - 9, 298, 18, 12), math.pi, 2 * math.pi, 3)
    if cansado:
        draw.ellipse(tela, (130, 60, 60), (x - 7, 311, 14, 10))
    else:
        draw.line(tela, (130, 60, 60), (x - 8, 314), (x + 8, 314), 3)
    # Braços digitando freneticamente
    for lado in (-1, 1):
        mao = (x + lado * 24, 408 + math.sin(t * 28 + lado) * 4)
        draw.line(tela, (70, 124, 180), (x + lado * 44, 352), (x + lado * 50, 390), 18)
        draw.line(tela, (70, 124, 180), (x + lado * 50, 390), mao, 16)
        draw.circle(tela, PELE, mao, 10)


def desenhar_mesa(tela, t):
    sombra(tela, (205, 520, 430, 40), 80)
    # Tampo e frente
    draw.polygon(tela, (190, 130, 82), ((240, 400), (600, 400), (628, 438), (212, 438)))
    draw.rect(tela, MADEIRA, (212, 438, 416, 14))
    draw.rect(tela, MADEIRA_ESCURA, (226, 452, 388, 84))
    for x in (236, 500):
        for y in (458, 496):
            draw.rect(tela, MADEIRA, (x, y, 104, 34), border_radius=3)
            draw.circle(tela, (232, 192, 84), (x + 52, y + 17), 4)

    # Monitor de costas, à esquerda
    draw.rect(tela, (70, 74, 84), (290, 398, 14, 18))
    draw.ellipse(tela, (56, 60, 70), (270, 410, 54, 12))
    draw.polygon(tela, (56, 60, 70), ((246, 318), (334, 328), (334, 398), (246, 404)))
    draw.polygon(tela, (84, 90, 102), ((253, 326), (327, 334), (327, 391), (253, 396)))
    draw.circle(tela, (180, 186, 196), (290, 362), 7)

    # Teclado
    draw.polygon(tela, (222, 224, 228), ((356, 414), (446, 414), (454, 432), (348, 432)))
    for y in (418, 423, 428):
        draw.line(tela, (150, 154, 164), (356, y), (446, y), 2)

    # Pilha de papéis, caneca e grampeador
    for i in range(7):
        draw.rect(tela, BRANCO if i % 2 else (218, 214, 204),
                  (516 + (i % 3) * 2, 410 - i * 5, 62, 6))
    draw.rect(tela, (214, 72, 66), (472, 392, 24, 28), border_radius=4)
    draw.circle(tela, (214, 72, 66), (498, 405), 8, 3)
    draw.ellipse(tela, (82, 48, 32), (474, 390, 20, 7))
    for i in range(2):
        pontos = [(479 + i * 9 + math.sin(t * 3 + y / 6 + i) * 3, 386 - y) for y in range(0, 26, 4)]
        draw.lines(tela, (246, 244, 240), False, pontos, 2)
    draw.rect(tela, (50, 90, 170), (584, 420, 28, 7), border_radius=3)
    draw.rect(tela, PRETO, (584, 429, 30, 4))


def desenhar_escritorio(tela, fundo, estado_chefe, dormindo, sono, t, bravo=False):
    tela.blit(fundo, (0, 0))
    desenhar_nuvens(tela, t)
    desenhar_relogio(tela)
    desenhar_porta(tela, estado_chefe, t, bravo)
    desenhar_funcionario(tela, dormindo, sono, t)
    desenhar_mesa(tela, t)
