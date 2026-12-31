class_name Predio
extends Node3D
## As duas torres: estrutura, escadas, elevadores e a decoração dos 14 andares.

const LAJE := 0.3
const TETO := Mundo.PE_DIREITO - LAJE
const NOMES_TORRE := {Mundo.TORRE_A: "Torre A", Mundo.TORRE_B: "Torre B"}
const NOMES_ANDAR := {
	Mundo.TORRE_A: ["Recepção", "Escritório (sua mesa)", "Call center", "Salas de reunião", "TI e servidores", "RH e descompressão", "Diretoria"],
	Mundo.TORRE_B: ["Café", "Restaurante", "Academia", "Arquivo e biblioteca", "Loja de colchões", "Coworking", "Cinema"],
}
static var fonte: Font = load("res://arte/VT323-Regular.ttf")

var mundo: Mundo
var luz: Luz
var materiais := {}
var sonecas: Array[Dictionary] = []
var computadores := {}
var moveis := {}               ## Vector2i(torre, andar) -> nós dos móveis daquele andar
var vidros: Malha

func nova_malha() -> Malha:
	var m := Malha.new()
	m.luz = luz
	return m

static func placa(pai: Node3D, t: String, p: Vector3, graus: float, tamanho: float, cor: Color) -> Label3D:
	var l := Label3D.new()
	l.text = t
	l.font = fonte
	l.font_size = 48
	l.outline_size = 0
	l.pixel_size = tamanho * 1.35 / 48.0
	l.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	l.alpha_cut = Label3D.ALPHA_CUT_DISCARD
	l.modulate = Color(cor.r * 0.85, cor.g * 0.85, cor.b * 0.85)
	l.position = Malha.g(p) + Vector3(0, tamanho * 0.35, 0)
	l.rotation.y = deg_to_rad(graus)
	l.double_sided = false
	l.visibility_range_end = 24.0
	pai.add_child(l)
	return l

func montar_andar(torre: int, n: int) -> void:
	if vidros == null:
		vidros = nova_malha()
	var a := Andar.new(self, torre, n)
	a.malha = nova_malha()
	a.textos = Node3D.new()
	add_child(a.textos)
	_estrutura(a)
	_escada(a)
	_elevador_e_banheiro(a)
	var fixo := a.malha.criar_no(self, materiais.mundo, "andar")
	fixo.set_meta("estrutura", true)
	a.malha = nova_malha()
	Decoracao.decorar(a)
	var no := a.malha.criar_no(self, materiais.mundo, "moveis")
	var gente := a.gente.criar_no(self, materiais.sentados, "gente")
	gente.extra_cull_margin = 2.0
	moveis[Vector2i(torre, n)] = [no, gente, a.textos]

func terminar() -> void:
	_cobertura(Mundo.TORRE_A)
	_cobertura(Mundo.TORRE_B)
	vidros.criar_no(self, materiais.vidro, "vidros")

## Esconde os móveis que não dá para ver direito, para o jogo ficar leve.
func mostrar_perto(p: Vector3, alcance_fora: int) -> void:
	var torre := Mundo.torre_em(p)
	var andar := Mundo.andar_em(p.z)
	for chave: Vector2i in moveis:
		var perto := absi(chave.y - andar) <= (1 if torre else alcance_fora)
		if torre and torre != chave.x:
			perto = perto and alcance_fora > 0
		for no: Node3D in moveis[chave]:
			no.visible = perto

# ---------- estrutura ----------
func _estrutura(a: Andar) -> void:
	var L := Mundo.LARGURA
	var F := Mundo.FRENTE
	var n := a.n
	var cor: Color = Decoracao.PISOS[a.torre][n]
	var borda := Cor.c(190, 180, 164, Cor.CONCRETO) if a.torre == Mundo.TORRE_A else Cor.c(160, 172, 178, Cor.CONCRETO)
	var teto := Cor.c(214, 210, 200, Cor.TETO)
	if n == 0:
		a.caixa(0, -F, -0.05, L, F, 0, cor)
	else:
		var u0: float = Mundo.POCO[0]
		var v0: float = Mundo.POCO[1]
		var u1: float = Mundo.POCO[2]
		var v1: float = Mundo.POCO[3]
		for r in [[0, -F, u0, F], [u1, -F, L, F], [u0, -F, u1, v0], [u0, v1, u1, F]]:
			a.caixa(r[0], r[1], -LAJE, r[2], r[3], -0.01, teto)
		for r in [[0.1, -F + 0.1, u0, F - 0.1], [u0, -F + 0.1, L, v0], [u0, v1, L, F - 0.1]]:
			a.caixa(r[0], r[1], -0.01, r[2], r[3], 0, cor)
	for r in [[-0.15, -F - 0.15, 0.05, F + 0.15], [-0.15, -F - 0.15, L, -F + 0.05], [-0.15, F - 0.05, L, F + 0.15]]:
		a.caixa(r[0], r[1], TETO, r[2], r[3], TETO + LAJE + 0.12, borda, false)
	for u in [4, 9, 14]:              # luminárias; algumas estão queimadas
		for v in [-10, -5, 0, 5, 10]:
			var queimada := luz.apagadas.has(Vector4i(a.torre, n, u, v))
			a.caixa(u - 0.6, v - 0.3, TETO - 0.04, u + 0.6, v + 0.3, TETO, Cor.c(120, 118, 108) if queimada else Cor.c(255, 246, 214), false, true, 0 if queimada else 3)
	a.caixa(L - 0.1, -F, 0, L + 0.15, F, TETO + LAJE, borda)
	a.caixa(L - 0.13, -F, 0, L - 0.1, F, TETO, Cor.c(190, 184, 166, Cor.PAREDE), false)
	for v in range(-14, 15, 4):
		a.caixa(-0.1, v - 0.12, 0, 0.15, v + 0.12, TETO, borda)
	for u in range(4, 24, 4):
		for v: float in [-F, F]:
			a.caixa(u - 0.12, v - 0.12, 0, u + 0.12, v + 0.12, TETO, borda)
	for v: float in [-F, F]:
		a.vidro(0.1, v - 0.04, 0, L, v + 0.04, TETO)
	if n:
		a.vidro(-0.04, -F, 0, 0.04, F, TETO)
		return
	a.vidro(-0.04, -F, 0, 0.04, -2, TETO)
	a.vidro(-0.04, 2, 0, 0.04, F, TETO)
	a.vidro(-0.04, -2, 2.6, 0.04, 2, TETO)
	a.caixa(-2.4, -2.6, 2.75, 0, 2.6, 2.95, Cor.c(60, 66, 78, Cor.METAL), false)
	for v: float in [-2.4, 2.4]:
		a.cilindro(-2.2, v, 0, 2.75, 0.08, 0.08, Cor.ACO)
		a.bloqueio(-2.3, v - 0.1, 0, -2.1, v + 0.1, 2.75)
	a.texto(NOMES_TORRE[a.torre].to_upper(), -2.45, 0, 3.05, 0.9)

func _escada(a: Andar) -> void:
	var u0: float = Mundo.POCO[0]
	var v0: float = Mundo.POCO[1]
	var u1: float = Mundo.POCO[2]
	var v1: float = Mundo.POCO[3]
	var parede := Cor.c(196, 186, 166, Cor.PAREDE)
	a.caixa(u0 - 0.15, v0, 0, u0, v1 + 0.1, TETO + LAJE, parede)
	a.caixa(u0 - 0.15, v1, 0, Mundo.LARGURA - 0.1, v1 + 0.1, TETO, parede)
	a.caixa(u1, v0, 0, u1 + 0.1, v1, TETO + LAJE, parede)
	a.caixa(22.06, v0 + 0.02, 0, 22.14, 7.7, TETO + LAJE, parede)
	a.texto("ESCADA", 22.1, v0 - 0.02, 2.75, 0.32, Color(0.4, 0.95, 0.55), "norte")
	a.caixa(u0, v0 - 0.01, 2.6, u1, v0 + 0.03, TETO, Cor.c(40, 70, 52), false)
	if a.n == Mundo.ANDARES - 1:
		a.caixa(u0, v0, 0, 22.1, v0 + 0.08, 1.1, Cor.ACO)
		return
	var meio := Mundo.PE_DIREITO / 2
	for i in 9:
		var cor := Cor.c(158, 152, 142, Cor.CONCRETO) if i % 2 else Cor.c(184, 178, 166, Cor.CONCRETO)
		a.caixa(u0, 5 + 0.3 * i, 0.2 * (i + 1) - 0.25, 22.06, 5.3 + 0.3 * i, 0.2 * (i + 1), cor)
		var h := meio + 0.2 * (i + 1)
		a.caixa(22.14, 7.4 - 0.3 * i, h - 0.25, u1, 7.7 - 0.3 * i, h, cor)
	a.caixa(u0, 7.7, meio - 0.25, u1, v1, meio, Cor.c(158, 152, 142, Cor.CONCRETO))
	if a.n == 0:
		a.caixa(22.14, v0, 0, u1, 7.7, 1.7, parede)

func _elevador_e_banheiro(a: Andar) -> void:
	a.caixa(22, 0, 0, 23.9, 2.4, TETO, Cor.c(180, 172, 156, Cor.PAREDE))
	a.caixa(21.96, 0.4, 0, 22, 2.0, 2.2, Cor.c(96, 102, 112), false)
	for v: float in [0.46, 1.23]:
		a.caixa(21.93, v, 0.03, 21.96, v + 0.71, 2.14, Cor.c(170, 178, 186, Cor.METAL), false)
	a.caixa(21.94, 2.12, 1.0, 22, 2.24, 1.3, Cor.GRAFITE, false)
	a.caixa(21.92, 2.15, 1.18, 21.94, 2.21, 1.24, Cor.c(255, 190, 60), false, true, 2)
	a.texto("%dº" % (a.n + 1), 21.93, 1.2, 2.4, 0.5, Color(0.95, 0.3, 0.22))
	a.texto(NOMES_ANDAR[a.torre][a.n], 21.97, 1.2, 2.95, 0.22, Color(0.2, 0.2, 0.25))

	var azulejo := Cor.c(180, 206, 206, Cor.AZULEJO)
	a.caixa(18, -14, 0, 18.12, -8, TETO, azulejo)
	a.caixa(18, -8.12, 0, 19, -8, TETO, azulejo)
	a.caixa(20.3, -8.12, 0, 23.9, -8, TETO, azulejo)
	a.caixa(19, -8.12, 2.2, 20.3, -8, TETO, azulejo)
	a.caixa(18.12, -13.9, 0, 23.86, -8.1, 0.006, Cor.c(150, 176, 176, Cor.AZULEJO), false)
	a.texto("BANHEIRO", 19.65, -7.97, 2.4, 0.25, Color(0.15, 0.35, 0.5), "sul")
	for i in 2:
		var v := -13.6 + i * 2
		a.caixa(21.6, v + 1.7, 0.15, 23.9, v + 1.76, 2.1, Cor.c(110, 146, 150, Cor.METAL))
		var p := a.peca(23.2, v + 0.8, 1)
		p.caixa(-0.22, -0.2, 0, 0.22, 0.3, 0.42, Cor.BRANCO)
		p.caixa(-0.26, -0.5, 0, 0.26, -0.2, 0.95, Cor.BRANCO)
		p.bloqueio(-0.26, -0.5, 0.26, 0.3, 0.6)
	a.caixa(18.12, -13, 0.8, 18.6, -10, 0.92, Cor.BRANCO)
	a.caixa(18.12, -13, 1.2, 18.14, -10, 2.1, Cor.c(120, 150, 164), false)

	a.caixa(20.4, 13.2, 0, 23.8, 13.8, 0.92, Cor.MADEIRA_CLARA)
	a.caixa(21, 13.3, 0.92, 21.5, 13.7, 1.35, Cor.GRAFITE, false)
	a.caixa(22.6, 13.2, 0.92, 23.6, 13.8, 0.95, Cor.ACO, false)
	Moveis.maquina(a.peca(23.4, -5.2, 1), Cor.c(196, 52, 58) if a.n % 2 == 0 else Cor.c(52, 100, 180))
	Moveis.planta(a.peca(23.4, -1))

func _cobertura(torre: int) -> void:
	var a := Andar.new(self, torre, Mundo.ANDARES - 1)
	a.malha = nova_malha()
	a.textos = self
	var L := Mundo.LARGURA
	var F := Mundo.FRENTE
	var h := TETO
	var cor := Cor.c(140, 138, 134, Cor.CONCRETO)
	a.caixa(-0.15, -F - 0.15, h, L + 0.15, F + 0.15, h + 0.35, cor)
	for r in [[-0.15, -F - 0.15, 0.1, F + 0.15], [L - 0.1, -F - 0.15, L + 0.15, F + 0.15], [0, -F - 0.15, L, -F + 0.1], [0, F - 0.1, L, F + 0.15]]:
		a.caixa(r[0], r[1], h + 0.35, r[2], r[3], h + 1.2, cor)
	a.caixa(16, -3, h + 0.35, 22, 3, h + 2.6, Cor.c(160, 160, 160, Cor.METAL))
	a.cilindro(6, 8, h + 0.35, h + 2.8, 1.5, 1.5, Cor.c(110, 140, 170, Cor.METAL), 12)
	a.caixa(0.3, -2.2, h + 1.2, 0.5, 2.2, h + 5, Cor.c(48, 54, 70))
	var letra := placa(self, "A" if torre == Mundo.TORRE_A else "B", a.p3(0.25, 0, h + 1.9), -90.0 * torre, 3.2, Color(1, 0.84, 0.36))
	letra.visibility_range_end = 60.0
	a.malha.criar_no(self, materiais.mundo, "cobertura")
