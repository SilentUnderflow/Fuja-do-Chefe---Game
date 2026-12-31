"""Fuja do Chefe 3D: durma no trabalho sem ser pego.

WASD = andar | SHIFT = correr | mouse = olhar | ESPAÇO (segurar) = dormir
E = elevador | ESC = pausar
"""
import json
import math
import sys
from pathlib import Path

from panda3d.core import loadPrcFileData

# O vsync derruba o jogo para 30 fps em algumas placas Intel, por isso o
# limite de 60 fps é feito pelo relógio do jogo.
# Bordas mais lisas, mas deixa o jogo umas 4 vezes mais lento em placas simples.
BORDAS_LISAS = False

loadPrcFileData("", f"""
window-title Fuja do Chefe
win-size 1280 720
sync-video false
clock-mode limited
clock-frame-rate 60
framebuffer-multisample {int(BORDAS_LISAS)}
multisamples {2 if BORDAS_LISAS else 0}
text-minfilter linear_mipmap_linear
""")

from direct.showbase.ShowBase import ShowBase                          # noqa: E402
from panda3d.core import (AntialiasAttrib, ClockObject, Fog, TextNode,  # noqa: E402
                          WindowProperties)

from broncas import sortear_bronca, sortear_desmaio                    # noqa: E402
from chefe import PERSEGUE, Chefe                                      # noqa: E402
from hud import AJUDA, Hud                                             # noqa: E402
from jardim import Jardim                                              # noqa: E402
from jogador import Jogador                                            # noqa: E402
from mundo import (ANDARES, TORRE_A, TORRE_B, Mundo, andar_em,         # noqa: E402
                   para_mundo, torre_em, z_andar)
from personagens import Boneco, BonecoChefe, Pedestre                  # noqa: E402
from predio import NOMES_ANDAR, NOMES_TORRE, Predio, fonte             # noqa: E402
from sons import Sons                                                  # noqa: E402

ARQUIVO_RECORDE = Path(__file__).with_name("recorde.json")
INICIO, JOGANDO, ELEVADOR, PAUSA, FIM = "inicio", "jogando", "elevador", "pausa", "fim"
SENSIBILIDADE = 0.09
ALTURA_OLHOS = 1.62
DURACAO_ELEVADOR = 1.4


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


class Jogo(ShowBase):
    def __init__(self):
        super().__init__()
        self.disableMouse()
        self.setBackgroundColor(0.84, 0.91, 0.95)
        self.render.setAntialias(AntialiasAttrib.MMultisample)
        self.camLens.setFov(75)
        self.camLens.setNearFar(0.1, 420)
        neblina = Fog("neblina")
        neblina.setColor(0.84, 0.91, 0.95)
        neblina.setLinearRange(70, 230)
        self.render.setFog(neblina)

        letra = fonte(self)
        self.mundo = Mundo()
        self.predio = Predio(self.render, self.mundo, letra)
        self.sonecas = self.predio.sonecas
        self.jardim = Jardim(self.render, self.mundo, letra, self.sonecas)
        self.mundo.grade((0, 0))            # a maior; pronta antes de o chefe precisar
        self.marcadores = [self._marcador(s, letra) for s in self.sonecas]
        self.boneco_chefe = BonecoChefe(self.render)
        self.pedestres = self._criar_pedestres()
        self.hud = Hud(self, letra)
        self.sons = Sons(self)

        self.recorde = ler_recorde()
        self.tempo = 0.0
        self.teclas = set()
        self.passada = self.passada_chefe = 0.0
        self.altura_camera = ALTURA_OLHOS
        self.reiniciar()
        self.fase = INICIO
        self.hud.mostrar_painel(
            "FUJA DO CHEFE",
            "Você trabalha no Edifício Cochilo e só quer dormir.\n"
            "Explore as duas torres e o jardim atrás dos\n"
            "melhores lugares para tirar uma soneca.\n\n"
            "Ouviu o DING do elevador? O chefe chegou.\n"
            "Se ele vir você dormindo, CORRA!\n"
            "E não deixe a barra de sono encher.\n\n" + AJUDA,
            "ENTER para começar")
        self._ligar_teclas()
        self.taskMgr.add(self._quadro, "jogo")

    # ---------- preparação ----------
    def _marcador(self, soneca, letra):
        t = TextNode("zzz")
        t.setFont(letra)
        t.setText("Zzz")
        t.setAlign(TextNode.ACenter)
        no = self.render.attachNewNode(t.generate())
        no.setPos(soneca.x, soneca.y, soneca.z + 1.7)
        no.setScale(0.4)
        no.setBillboardPointEye()
        no.setFogOff()
        return no

    def _criar_pedestres(self):
        rotas = [([(12, 1.2), (19, 1.2), (19, 12), (18.6, 1.2), (12, 1.2), (8.6, 8.6), (1, 12), (8.6, 8.6)], 1.3),
                 ([(-12, -1), (-18.8, -1), (-18.8, -14), (-18.8, -1), (-12, -1), (-8.6, -8.6)], 1.5),
                 ([(1, 12), (1, 20.5), (4, 21.5), (1, 20.5), (1, 12), (-8.6, 8.6), (-12, 0), (-8.6, 8.6)], 1.1),
                 ([(5, -13), (5, -28)], 1.6)]
        visual = [((240, 194, 158), (196, 92, 88), (60, 70, 110), (52, 36, 30)),
                  ((122, 80, 56), (108, 160, 104), (90, 84, 76), (28, 24, 26)),
                  ((198, 142, 104), (214, 164, 72), (50, 54, 70), (90, 56, 36)),
                  ((226, 172, 132), (140, 104, 176), (44, 60, 80), (150, 98, 48))]
        return [Pedestre(Boneco(self.render, *v), r, vel) for v, (r, vel) in zip(visual, rotas)]

    def _ligar_teclas(self):
        for tecla in ("w", "a", "s", "d", "space", "shift", "arrow_up", "arrow_down",
                      "arrow_left", "arrow_right"):
            self.accept(tecla, self.teclas.add, [tecla])
            self.accept("shift-" + tecla, self.teclas.add, [tecla])
            self.accept(tecla + "-up", self.teclas.discard, [tecla])
        for tecla in ("e", "r", "q", "enter", "escape", *"1234567"):
            self.accept(tecla, self.apertar, [tecla])
            self.accept("shift-" + tecla, self.apertar, [tecla])
        self.accept("window-event", self._janela)

    def _janela(self, janela):
        self.windowEvent(janela)
        if self.win and self.win.getProperties().hasForeground() \
                and not self.win.getProperties().getForeground():
            self.teclas.clear()
            if self.fase == JOGANDO:
                self.pausar()

    def prender_mouse(self, sim):
        if not hasattr(self.win, "requestProperties"):
            return
        p = WindowProperties()
        p.setCursorHidden(sim)
        self.win.requestProperties(p)
        if sim:
            self._centralizar()

    def _centralizar(self):
        return self.win.movePointer(0, self.win.getXSize() // 2, self.win.getYSize() // 2)

    def reiniciar(self):
        self.jogador = Jogador(0, -27, 0)
        self.chefe = Chefe(self.mundo)
        for s in self.sonecas:
            s.descoberto = False
        self.fase = JOGANDO
        self.hud.avisar("", 0)
        self.viagem = None                  # (tempo, andar) durante o elevador
        self.teclas.clear()

    # ---------- comandos ----------
    def apertar(self, tecla):
        if self.fase == INICIO and tecla == "enter":
            self.fase = JOGANDO
            self._voltar_ao_jogo()
        elif self.fase == FIM and tecla in ("r", "enter"):
            self.reiniciar()
            self._voltar_ao_jogo()
        elif self.fase == PAUSA and tecla in ("escape", "enter"):
            self.fase = JOGANDO
            self._voltar_ao_jogo()
        elif self.fase in (PAUSA, INICIO, FIM) and tecla == "q":
            sys.exit()
        elif self.fase == JOGANDO and tecla == "escape":
            self.pausar()
        elif self.fase == JOGANDO and tecla == "e" and self.no_elevador() and not self.viagem:
            self._abrir_elevador()
        elif self.fase == ELEVADOR and tecla in ("e", "escape"):
            self.fase = JOGANDO
            self._voltar_ao_jogo()
        elif self.fase == ELEVADOR and tecla in "1234567":
            self.fase = JOGANDO
            self._voltar_ao_jogo()
            if int(tecla) - 1 != andar_em(self.jogador.z):
                self.viagem = [0.0, int(tecla) - 1]

    def _voltar_ao_jogo(self):
        self.hud.painel.hide()
        self.prender_mouse(True)

    def pausar(self):
        self.fase = PAUSA
        self.prender_mouse(False)
        self.hud.mostrar_painel("PAUSA", "\n" + AJUDA + "\n\nAs torres têm escada e elevador.\n"
                                "Procure os \"Zzz\" amarelos.", "ESC = voltar      Q = sair")

    def _abrir_elevador(self):
        self.fase = ELEVADOR
        torre = torre_em(self.jogador.x, self.jogador.y)
        aqui = andar_em(self.jogador.z)
        linhas = [f"{n + 1}  -  {nome}" + ("   (você está aqui)" if n == aqui else "")
                  for n, nome in enumerate(NOMES_ANDAR[torre])]
        self.hud.mostrar_painel(NOMES_TORRE[torre].upper(), "\n".join(linhas),
                                "Aperte de 1 a 7      E = cancelar")

    def no_elevador(self):
        j = self.jogador
        torre = torre_em(j.x, j.y)
        if torre is None:
            return False
        x, y = para_mundo(torre, 21.0, 1.2)
        return math.hypot(j.x - x, j.y - y) < 1.7 and abs(j.z - z_andar(andar_em(j.z))) < 0.3

    # ---------- laço do jogo ----------
    def _quadro(self, tarefa):
        dt = min(ClockObject.getGlobalClock().getDt(), 0.05)
        if self.fase == JOGANDO and self.mouseWatcherNode.hasMouse():
            meio_x, meio_y = self.win.getXSize() // 2, self.win.getYSize() // 2
            ponteiro = self.win.getPointer(0)
            dx, dy = ponteiro.getX() - meio_x, ponteiro.getY() - meio_y
            if self._centralizar():
                self.olhar(dx, dy)
        self.passo(dt)
        return tarefa.cont

    def olhar(self, dx, dy):
        fator = SENSIBILIDADE * (0.3 if self.jogador.dormindo else 1)
        self.jogador.direcao = (self.jogador.direcao - dx * fator) % 360
        self.jogador.inclinacao = max(-80, min(80, self.jogador.inclinacao - dy * fator))

    def passo(self, dt):
        """Avança o jogo inteiro em dt segundos."""
        self.tempo += dt
        if self.fase in (JOGANDO, ELEVADOR):
            self._simular(dt)
        if self.fase != PAUSA:
            self.jardim.atualizar(dt, self.tempo, self.jogador)
            for p in self.pedestres:
                p.atualizar(dt)
        self._desenhar(dt)

    def _simular(self, dt):
        j, c, k = self.jogador, self.chefe, self.teclas
        frente = bool(k & {"w", "arrow_up"}) - bool(k & {"s", "arrow_down"})
        lado = bool(k & {"d", "arrow_right"}) - bool(k & {"a", "arrow_left"})
        if self.fase == ELEVADOR or self.viagem:
            frente = lado = 0
        dormir = "space" in k and not self.viagem and self.fase == JOGANDO
        antes = j.x, j.y
        j.achar_lugar(self.sonecas)
        achado = j.atualizar(dt, self.mundo, frente, lado, "shift" in k, dormir, c.dificuldade)
        if self.jardim.bate_no_carro(j.x, j.y, j.z) and not self.jardim.bate_no_carro(*antes, j.z):
            j.x, j.y = antes
        if achado:
            self.sons.tocar("premio", 0.7)
            self.hud.avisar(f"Lugar novo: {achado.nome}!  +{100 * achado.bonus} pontos", 4)
        if self.viagem:
            self._viajar(dt)

        pegou = c.atualizar(dt, j)
        for evento in c.eventos:
            self._reagir(evento)
        c.eventos.clear()
        if pegou:
            self.sons.tocar("grito")
            self.terminar("PEGO NO FLAGRA!", sortear_bronca())
        elif j.desmaiou:
            j.dormindo = True
            self.terminar("APAGOU DE SONO!", sortear_desmaio())

    def _viajar(self, dt):
        antes = self.viagem[0]
        self.viagem[0] += dt
        if antes < DURACAO_ELEVADOR / 2 <= self.viagem[0]:
            j = self.jogador
            torre = torre_em(j.x, j.y)
            j.x, j.y = para_mundo(torre, 21.0, 1.2)
            j.z = z_andar(self.viagem[1])
            j.direcao, j.inclinacao = 90.0 * torre, 0.0
            self.sons.tocar("ding", 0.35)
        if self.viagem[0] >= DURACAO_ELEVADOR:
            self.viagem = None

    def _reagir(self, evento):
        if evento == "chegou":
            self.sons.tocar("ding", 1.0)
            self.hud.avisar("DING! O chefe saiu do elevador por aqui.", 3.5)
        elif evento == "viu":
            self.sons.tocar("grito")
            self.hud.avisar("“EI! VOCÊ ESTÁ DORMINDO?!”", 3)
        elif evento == "desistiu":
            self.hud.avisar("Ele perdeu você de vista.", 3)
        elif evento == "saiu":
            self.hud.avisar("O chefe foi embora. Por enquanto.", 3)

    def terminar(self, titulo, mensagem):
        self.fase = FIM
        self.prender_mouse(False)
        pontos = int(self.jogador.pontos)
        achados = sum(s.descoberto for s in self.sonecas)
        resultado = f"Você fez {pontos} pontos"
        if pontos > self.recorde:
            self.recorde = pontos
            salvar_recorde(pontos)
            resultado += "  -  NOVO RECORDE!"
        self.hud.mostrar_painel(titulo, f"\n“{mensagem}”\n\n{resultado}\n"
                                f"Lugares de soneca descobertos: {achados} de {len(self.sonecas)}",
                                "R = jogar de novo      Q = sair")

    # ---------- imagem e som ----------
    def _desenhar(self, dt):
        j, c, t = self.jogador, self.chefe, self.tempo
        altura = 1.05 if j.dormindo else ALTURA_OLHOS
        self.altura_camera += (altura - self.altura_camera) * min(1, dt * 6)
        balanco = math.sin(self.passada * 3.1) * 0.035 if j.velocidade else 0
        alvo_z = j.z + self.altura_camera + balanco
        z = self.camera.getZ()                 # suaviza os degraus
        z = alvo_z if abs(alvo_z - z) > 1 else z + (alvo_z - z) * min(1, dt * 14)
        self.camera.setPos(j.x, j.y, z)
        tombo = 9 + math.sin(t * 1.6) * 2 if j.dormindo else 0
        self.camera.setHpr(j.direcao, j.inclinacao, self.camera.getR() + (tombo - self.camera.getR()) * min(1, dt * 5))

        self.predio.mostrar_perto(j.x, j.y, j.z)

        perseguindo = c.estado == PERSEGUE
        no = self.boneco_chefe.no
        no.setPos(*c.pos)
        no.setH(c.direcao)
        parado = self.fase in (PAUSA, FIM)
        self.boneco_chefe.animar(0 if parado else dt, c.velocidade)
        self.boneco_chefe.bravo(perseguindo, t)

        for s, m in zip(self.sonecas, self.marcadores):
            d = math.dist((j.x, j.y, j.z), (s.x, s.y, s.z))
            if d > 16 or abs(s.z - j.z) > 2.5 or j.dormindo:
                m.hide()
                continue
            m.show()
            m.setZ(s.z + 1.7 + math.sin(t * 2.5) * 0.08)
            m.setColorScale(*((0.5, 0.95, 0.55, 1) if s.descoberto else (1, 0.82, 0.25, 1)))

        self._tocar_ambiente(dt)
        v = self.viagem
        self.hud.escurecer(0 if not v else 1.6 * math.sin(math.pi * min(1, v[0] / DURACAO_ELEVADOR)))
        self.hud.atualizar(dt, t, j, self.recorde, self.sonecas, self._nome_do_local(),
                           self._alerta(), self._dica())

    def _tocar_ambiente(self, dt):
        j, c = self.jogador, self.chefe
        ativo = self.fase in (JOGANDO, ELEVADOR)
        distancia = math.dist((j.x, j.y, j.z), (0, 0, 1))
        dentro = torre_em(j.x, j.y) is not None
        self.sons.continuo("agua", max(0, 1 - distancia / 38) * (0.25 if dentro else 0.6) if ativo else 0)
        self.sons.continuo("ronco", 0.4 if ativo and j.dormindo and j.tempo_cochilo > 0.6 else 0)
        if not ativo:
            return
        self.passada += j.velocidade * dt
        if j.velocidade and self.passada > 2.03:
            self.passada -= 2.03
            self.sons.tocar("passo", 0.18)
        self.passada_chefe += c.velocidade * dt
        if self.passada_chefe > 1.0:
            self.passada_chefe = 0.0
            if c.presente and abs(c.z - j.z) < 3:
                self.sons.tocar("passo", 1.1 - c.distancia(j) / 20)

    def _nome_do_local(self):
        j = self.jogador
        torre = torre_em(j.x, j.y)
        if torre is None:
            return "Rotatória" if math.hypot(j.x, j.y) < 13 else "Pracinha" if j.y > 18 and abs(j.x) < 8 else "Jardim"
        n = andar_em(j.z)
        return f"{NOMES_TORRE[torre]}, {n + 1}º andar\n{NOMES_ANDAR[torre][n]}"

    def _alerta(self):
        c, j = self.chefe, self.jogador
        if self.fase != JOGANDO or not c.presente:
            return ""
        if c.estado == PERSEGUE:
            return "CORRE!!!"
        if c.desconfianca > 0:
            return "ACORDA!"
        if abs(c.z - j.z) < 2.5 and c.distancia(j) < 22:
            # Diz de que lado ele vem, em relação a para onde você olha.
            angulo = math.degrees(math.atan2(-(c.x - j.x), c.y - j.y)) - j.direcao
            angulo = (angulo + 180) % 360 - 180
            lado = ("à frente" if abs(angulo) < 45 else "atrás" if abs(angulo) > 135
                    else "à esquerda" if angulo > 0 else "à direita")
            return f"Chefe {lado}: {int(c.distancia(j))} m"
        return ""

    def _dica(self):
        j = self.jogador
        if self.fase != JOGANDO or self.viagem or j.dormindo:
            return ""
        if self.no_elevador():
            return "E = chamar o elevador"
        if j.lugar:
            return f"Segure ESPAÇO: {j.lugar.nome} (bônus x{j.lugar.bonus})"
        return ""


if __name__ == "__main__":
    Jogo().run()
