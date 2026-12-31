class_name Jardim
extends Node3D
## Área externa: jardim, rotatória com chafariz, rua, cidade e o táxi.

const RAIO_CARRO := 8.75
const POSTES := [[-12.6, 4.5], [12.6, 4.5], [-12.6, -4.5], [12.6, -4.5], [2.4, 19], [-2.4, 19], [6.3, -16], [-6.3, -16], [6.3, -28], [-6.3, -28]]

var mundo: Mundo
var luz: Luz
var materiais := {}
var sonecas: Array[Dictionary]
var malha: Malha
var gente: Malha
var sorte := RandomNumberGenerator.new()
var carro: Node3D
var angulo := 0.0
var velocidade := 0.0

func _nova() -> Malha:
	var m := Malha.new()
	m.luz = luz
	return m

func montar() -> void:
	sorte.seed = 7
	malha = _nova()
	_chao()
	_chafariz()
	_plantas()
	_bancos_e_postes()
	_portaria()
	malha.criar_no(self, materiais.mundo, "jardim")
	_cidade()
	_taxi()

# As peças de Moveis funcionam aqui com estas quatro funções.
func caixa(x0: float, y0: float, z0: float, x1: float, y1: float, z1: float, cor: Color, solido := true, opaco := true, brilho := 0) -> void:
	malha.caixa(Vector3(x0, y0, z0), Vector3(x1, y1, z1), cor, brilho)
	if solido:
		mundo.solido(Vector3(x0, y0, z0), Vector3(x1, y1, z1), opaco)

func cilindro(x: float, y: float, z0: float, z1: float, r0: float, r1: float, cor: Color, lados := 8) -> void:
	malha.cilindro(x, y, z0, z1, r0, r1, cor, lados)

func esfera(x: float, y: float, z: float, r: float, cor: Color, rz: float) -> void:
	malha.esfera(Vector3(x, y, z), Vector3(r, r, rz), cor)

func bloqueio(x0: float, y0: float, z0: float, x1: float, y1: float, z1: float) -> void:
	mundo.solido(Vector3(x0, y0, z0), Vector3(x1, y1, z1))

func _chao() -> void:
	var calcada := Cor.c(170, 162, 146, Cor.PEDRA)
	var asfalto := Cor.c(84, 86, 94, Cor.ASFALTO)
	var faixa := Cor.c(214, 210, 196)
	for i in range(-14, 14):
		for j in range(-10, 10):
			var t := sorte.randi_range(-8, 8)
			malha.piso(i * 3.7, j * 3.4, i * 3.7 + 3.7, j * 3.4 + 3.4, 0.0, Cor.c(96 + t, 138 + t, 76, Cor.GRAMA))
	malha.piso(-4.4, -80, 4.4, -9, 0.03, asfalto)
	malha.anel(0, 0, 11, 13, 0.04, calcada)
	malha.anel(0, 0, 5.8, 11.05, 0.05, asfalto)
	for l: float in [-1.0, 1.0]:
		malha.piso(minf(l * 12.6, l * 20), -2.2, maxf(l * 12.6, l * 20), 2.2, 0.045, calcada)
		malha.piso(minf(l * 17.6, l * 20), -16, maxf(l * 17.6, l * 20), 16, 0.035, calcada)
		malha.piso(minf(l * 4.4, l * 5.6), -32, maxf(l * 4.4, l * 5.6), -11.5, 0.06, calcada)
		for i in 5:
			malha.piso(minf(l * 6.3, l * 10.7), -1.9 + i * 0.8, maxf(l * 6.3, l * 10.7), -1.5 + i * 0.8, 0.065, faixa)
	malha.piso(-1.6, 12.6, 1.6, 20, 0.045, calcada)
	malha.anel(0, 25, 0, 6, 0.04, calcada, 28)
	for i in 5:
		malha.piso(-1.9 + i * 0.8, 6.3, -1.5 + i * 0.8, 10.7, 0.065, faixa)
	for i in 6:
		malha.piso(-0.08, -14 - i * 3.4, 0.08, -12.4 - i * 3.4, 0.055, faixa)

func _chafariz() -> void:
	malha.cilindro(0, 0, 0, 0.14, 6, 6, Cor.c(196, 188, 172, Cor.CONCRETO), 32)
	mundo.solido_redondo(0, 0, 6, 0, 0.14, 13)
	malha.anel(0, 0, 5.2, 5.85, 0.16, Cor.c(84, 130, 70, Cor.GRAMA), 32)
	for i in 56:
		var a := TAU * i / 56
		if minf(absf(sin(a)), absf(cos(a))) < 0.16:
			continue
		var cor: Color = [Cor.c(236, 90, 110), Cor.c(250, 206, 80), Cor.c(240, 240, 250), Cor.c(170, 110, 210)][i % 4]
		malha.cilindro(cos(a) * 5.5, sin(a) * 5.5, 0.15, 0.36, 0.02, 0.02, Cor.c(70, 130, 60), 3)
		malha.esfera(Vector3(cos(a) * 5.5, sin(a) * 5.5, 0.4), Vector3(0.1, 0.1, 0.08), cor, 5)
	malha.cilindro(0, 0, 0.14, 0.7, 4.1, 4.0, Cor.ROCHA, 28, false)
	malha.anel(0, 0, 3.6, 4.06, 0.7, Cor.ROCHA, 28)
	malha.anel(0, 0, 0, 3.62, 0.52, Cor.c(56, 116, 146), 28)
	mundo.solido_redondo(0, 0, 4.0, 0, 0.7, 15)
	for t in [[0.5, 1.9, 0.6, 0.35], [1.7, 2.1, 0.4, 2.1], [2.1, 3.1, 0.3, 0.22], [3.0, 3.3, 0.25, 1.2], [3.3, 4.1, 0.18, 0.1]]:
		malha.cilindro(0, 0, t[0], t[1], t[2], t[3], Cor.ROCHA, 16)
	malha.anel(0, 0, 0, 2.0, 2.12, Cor.c(80, 146, 176), 16)
	malha.anel(0, 0, 0, 1.12, 3.32, Cor.c(80, 146, 176), 16)
	malha.esfera(Vector3(0, 0, 4.2), Vector3.ONE * 0.24, Cor.c(210, 170, 80, Cor.METAL))
	mundo.solido_redondo(0, 0, 0.9, 0, 4.2, 4)

	var agua := _nova()
	_cortina(agua, 0.54, 2.12, 2.45, 2.1)
	_cortina(agua, 2.14, 3.32, 1.5, 1.2)
	for i in 12:
		_jato(agua, TAU * i / 12, 3.5, 1.7, 0.6, 2.2, 0.1)
	for i in 6:
		_jato(agua, TAU * i / 6, 0.05, 0.8, 4.3, 0.7, 0.07)
	agua.criar_no(self, materiais.agua, "agua")
	sonecas.append({"nome": "Beirada do chafariz", "pos": Vector3(0, -4.7, 0.14), "bonus": 3, "descoberto": false})

func _fita(m: Malha, esq: Array, dir_: Array, ru: float, rv: float) -> void:
	var k := m.v.size()
	for i in esq.size():
		var t := float(i) / (esq.size() - 1) * rv
		m.vertice(esq[i], Color.WHITE, Vector3.UP, 2, Vector2(0, t))
		m.vertice(dir_[i], Color.WHITE, Vector3.UP, 2, Vector2(ru, t))
		if i:
			var o := k + i * 2
			m.idx.append_array(PackedInt32Array([o - 2, o - 1, o, o - 1, o + 1, o]))

func _cortina(m: Malha, z0: float, z1: float, r0: float, r1: float) -> void:
	for i in 20:
		var linhas := []
		for ang: float in [TAU * i / 20, TAU * (i + 1) / 20]:
			var pontos := []
			for k in 5:
				var f := k / 4.0        # a água abre um pouco e cai em curva
				var r := r1 + (r0 - r1) * sqrt(f)
				pontos.append(Vector3(cos(ang) * r, sin(ang) * r, lerpf(z1, z0, f)))
			linhas.append(pontos)
		_fita(m, linhas[0], linhas[1], 0.5, (z1 - z0) * 0.7)

func _jato(m: Malha, ang: float, r0: float, r1: float, z0: float, altura: float, largura: float) -> void:
	var l := Vector3(-sin(ang), cos(ang), 0) * largura
	var esq := []
	var dir_ := []
	for k in 11:
		var f := k / 10.0
		var r := lerpf(r0, r1, f)
		var p := Vector3(cos(ang) * r, sin(ang) * r, z0 + 4 * altura * f * (1 - f))
		esq.append(p - l)
		dir_.append(p + l)
	_fita(m, esq, dir_, 0.3, 2.0)

func _arvore(x: float, y: float, porte := 1.0) -> void:
	malha.cilindro(x, y, 0, 2.4 * porte, 0.22 * porte, 0.14 * porte, Cor.c(100, 72, 54, Cor.MADEIRA), 6)
	var tom := sorte.randi_range(-14, 14)
	for t in [[0.0, 0.0, 3.3, 1.35], [0.8, 0.3, 2.8, 0.95], [-0.7, 0.5, 2.9, 1.0], [0.1, -0.8, 2.7, 0.95]]:
		malha.esfera(Vector3(x + t[0] * porte, y + t[1] * porte, t[2] * porte), Vector3(1, 1, 0.9) * t[3] * porte, Cor.c(78 + tom, 128 + tom, 66, Cor.FOLHA), 7)
	mundo.solido(Vector3(x - 0.2, y - 0.2, 0), Vector3(x + 0.2, y + 0.2, 2.2))

func _cerca(x0: float, y0: float, x1: float, y1: float, h := 1.1) -> void:
	caixa(x0, y0, 0, x1, y1, h, Cor.c(66, 116, 62, Cor.FOLHA))

func _plantas() -> void:
	for l: float in [-1.0, 1.0]:
		for t in [[15, 6, 1.1], [15, -6, 1.1], [13, 13, 1.3], [14.5, 21, 1.2], [9, 29, 1.2], [8.8, 17, 1], [13, -14, 1.3], [9.5, -20, 1.1], [14.5, -26, 1.2],
				[25, 20, 1.4], [33, 24, 1.2], [42, 20, 1.4], [47, 28, 1.1], [28, 29, 1.1], [25, -20, 1.4], [34, -25, 1.2], [43, -20, 1.4], [48, 0, 1]]:
			_arvore(l * t[0], t[1], t[2])
		_cerca(l * 7.5, 21.5, l * 8.1, 27)
		_cerca(l * 6.6, -31, l * 7.2, -14.5, 0.8)
		_cerca(l * 50.4, -33, l * 51.4, 33, 2.4)
		_cerca(l * 4.4, -33.4, l * 51.4, -32.4, 2.4)
	_cerca(-51.4, 32.4, 51.4, 33.4, 2.4)
	for i in 420:
		var x := sorte.randf_range(-49, 49)
		var y := sorte.randf_range(-31, 31)
		if Vector2(x, y).length() < 13.5 or absf(x) < 7.5 or Vector2(x, y - 25).length() < 7 or (absf(x) > 17 and absf(y) < 17) or (absf(x) < 20 and absf(y) < 2.6):
			continue
		if sorte.randf() < 0.6:
			malha.cilindro(x, y, 0, sorte.randf_range(0.15, 0.35), 0.09, 0, Cor.c(92, 140, 70), 4)
		else:
			malha.cilindro(x, y, 0, 0.2, 0.015, 0.015, Cor.c(80, 140, 64), 3)
			malha.esfera(Vector3(x, y, 0.22), Vector3(0.07, 0.07, 0.05), Cor.ROUPAS[sorte.randi_range(0, 4)], 4)

func _bancos_e_postes() -> void:
	for t in [[-4.6, 25, 3], [4.6, 25, 1], [0, 29.6, 2], [-14.8, 3.4, 2], [14.8, 3.4, 2], [-14.8, -3.4, 0], [14.8, -3.4, 0]]:
		Moveis.banco(Peca.new(self, t[0], t[1], t[2]))
	for t in POSTES:
		malha.cilindro(t[0], t[1], 0, 3.4, 0.07, 0.05, Cor.GRAFITE, 6)
		malha.esfera(Vector3(t[0], t[1], 3.55), Vector3.ONE * 0.2, Cor.c(255, 236, 180), 6, 3)
		mundo.solido(Vector3(t[0] - 0.1, t[1] - 0.1, 0), Vector3(t[0] + 0.1, t[1] + 0.1, 3.4))
	_arvore(0, 25, 1.5)
	malha.cilindro(0, 25, 0, 0.45, 1.1, 1.1, Cor.ROCHA, 14)
	mundo.solido_redondo(0, 25, 1.1, 0, 0.45, 5)
	sonecas.append({"nome": "Banco da pracinha", "pos": Vector3(0, 28.7, 0), "bonus": 2, "descoberto": false})

func _portaria() -> void:
	caixa(4.6, -31.8, 0, 6.4, -29.6, 2.5, Cor.c(196, 186, 166, Cor.PAREDE))
	caixa(4.4, -32, 2.5, 6.6, -29.4, 2.7, Cor.c(130, 62, 54), false)
	caixa(4.55, -31.4, 1.1, 4.6, -30, 2.0, Cor.c(230, 200, 130), false, true, 3)
	for i in 9:
		caixa(-4.4 + i, -32.6, 0.95, -3.4 + i, -32.5, 1.1, Cor.c(200, 54, 46) if i % 2 else Cor.BRANCO, false)
	mundo.solido(Vector3(-4.6, -33, 0), Vector3(4.6, -32.4, 2.4), false)
	for x: float in [-4.7, 4.7]:
		caixa(x - 0.3, -33.2, 0, x + 0.3, -32.4, 4.6, Cor.ROCHA)
	caixa(-5, -33, 4.6, 5, -32.6, 5.7, Cor.c(52, 58, 74), false)
	for t in [[-33.03, 0.0], [-32.57, 180.0]]:
		var l := Predio.placa(self, "EDIFÍCIO COCHILO", Vector3(0, t[0], 4.85), t[1], 0.85, Color(1, 0.85, 0.4))
		l.visibility_range_end = 60.0

func _cidade() -> void:
	var m := _nova()
	m.piso(-170, -170, 170, -34, -0.06, Cor.c(110, 116, 106, Cor.CONCRETO))
	m.piso(-170, 34, 170, 170, -0.06, Cor.c(110, 116, 106, Cor.CONCRETO))
	for x: float in [-111.0, 111.0]:
		m.piso(x - 59, -34, x + 59, 34, -0.06, Cor.c(110, 116, 106, Cor.CONCRETO))
	for i in 60:
		var a := sorte.randf_range(0, TAU)
		var d := sorte.randf_range(82, 135)
		var x := cos(a) * d
		var y := sin(a) * d
		var w := sorte.randf_range(5, 10)
		var l := sorte.randf_range(5, 10)
		if y < 0 and absf(x) < w + 6:
			continue
		var t := sorte.randi_range(100, 160)
		m.caixa(Vector3(x - w, y - l, 0), Vector3(x + w, y + l, sorte.randf_range(8, 42)), Cor.c(t, t + 4, t + 12, Cor.JANELA))
	m.criar_no(self, materiais.mundo, "cidade")

func _taxi() -> void:
	var m := _nova()
	var amarelo := Cor.c(230, 180, 50, Cor.METAL)
	var cx := func(x0: float, y0: float, z0: float, x1: float, y1: float, z1: float, cor: Color, b := 0) -> void:
		m.caixa(Vector3(x0, y0, z0), Vector3(x1, y1, z1), cor, b)
	cx.call(-0.85, -2, 0.35, 0.85, 2, 0.95, amarelo)
	cx.call(-0.75, -1.2, 0.95, 0.75, 0.8, 1.5, Cor.c(60, 76, 92))
	cx.call(-0.78, -1.2, 1.5, 0.78, 0.8, 1.58, amarelo)
	cx.call(-0.3, -0.4, 1.58, 0.3, -0.1, 1.78, Cor.c(250, 240, 200), 2)
	for x: float in [-0.6, 0.3]:
		cx.call(x, 2, 0.6, x + 0.3, 2.03, 0.78, Cor.c(255, 246, 200), 2)
		cx.call(x, -2.03, 0.6, x + 0.3, -2, 0.78, Cor.c(230, 50, 40), 2)
	for x: float in [-0.86, 0.86]:
		for y: float in [-1.25, 1.25]:
			m.esfera(Vector3(x, y, 0.36), Vector3(0.12, 0.36, 0.36), Cor.c(34, 34, 38), 8)
	carro = m.criar_no(self, materiais.mundo, "taxi")

func atualizar(dt: float, j: Vector3) -> void:
	# O táxi roda sem parar, mas freia se você estiver na frente.
	var f := angulo + 0.55
	var livre := j.z > 2.0 or Vector2(j.x, j.y).distance_to(Vector2(cos(f), sin(f)) * RAIO_CARRO) > 3.4
	velocidade += ((0.42 if livre else 0.0) - velocidade) * minf(1.0, dt * (2.0 if livre else 9.0))
	angulo = fposmod(angulo + velocidade * dt, TAU)
	carro.position = Malha.g(Vector3(cos(angulo) * RAIO_CARRO, sin(angulo) * RAIO_CARRO, 0.04))
	carro.rotation.y = angulo

func bate_no_carro(p: Vector3) -> bool:
	if p.z > 1.5:
		return false
	var d := (Vector2(p.x, p.y) - Vector2(cos(angulo), sin(angulo)) * RAIO_CARRO).rotated(-angulo)
	return absf(d.x) < 1.15 and absf(d.y) < 2.3
