class_name Moveis
extends RefCounted
## Móveis e objetos. Cada função monta um móvel dentro de uma Peca.

static func c(r: float, g: float, b: float, t := 0) -> Color:
	return Cor.c(r, g, b, t)

static func cadeira(p: Peca, a: float, b: float, cor := Cor.c(66, 72, 90, Cor.TECIDO)) -> void:
	p.cilindro(a, b, 0, 0.05, 0.26, 0.2, Cor.GRAFITE, 5)
	p.cilindro(a, b, 0.05, 0.42, 0.03, 0.03, Cor.ACO, 4)
	p.caixa(a - 0.24, b - 0.22, 0.42, a + 0.24, b + 0.24, 0.5, cor)
	p.caixa(a - 0.22, b - 0.28, 0.55, a + 0.22, b - 0.2, 1.05, cor)

## Mesa com computador. Quem usa fica em b = -0.75, olhando para a frente.
static func estacao(p: Peca, n := 0, ocupada := true, divisoria := Cor.c(120, 150, 170, Cor.TECIDO)) -> void:
	p.caixa(-0.8, -0.35, 0.7, 0.8, 0.35, 0.75, Cor.MADEIRA_CLARA)
	p.caixa(-0.78, -0.33, 0, -0.72, 0.33, 0.7, Cor.ACO)
	p.caixa(0.4, -0.3, 0.05, 0.78, 0.33, 0.7, Cor.ACO)
	p.caixa(-0.85, 0.35, 0, 0.85, 0.41, 1.25, Cor.com(divisoria, Cor.TECIDO))
	monitor(p, c(110, 200, 226) if n % 3 else c(130, 220, 150))
	p.caixa(-0.22, -0.2, 0.75, 0.22, -0.05, 0.77, Cor.BRANCO)
	p.caixa(0.45, -0.1, 0.75, 0.68, 0.2, 0.75 + 0.03 * (1 + n % 5), Cor.BRANCO)
	p.cilindro(-0.5, 0.05, 0.75, 0.85, 0.045, 0.045, Cor.ROUPAS[n % 5], 5)
	p.bloqueio(-0.85, -0.35, 0.85, 0.41, 1.25)
	if ocupada:
		p.sentar(0, -0.75, n)
		p.bloqueio(-0.3, -1.0, 0.3, -0.35, 1.3)
	else:
		cadeira(p, 0, -0.75)

## Monitor de tubo, daqueles antigos.
static func monitor(p: Peca, tela: Color) -> void:
	p.caixa(-0.12, 0.05, 0.75, 0.12, 0.28, 0.8, Cor.GRAFITE)
	p.caixa(-0.26, 0.02, 0.8, 0.26, 0.12, 1.2, c(196, 188, 168))
	p.caixa(-0.18, 0.12, 0.84, 0.18, 0.33, 1.14, c(176, 168, 150))
	p.caixa(-0.21, 0.01, 0.85, 0.21, 0.02, 1.16, Cor.com(tela, Cor.TELA), 2)

static func sofa(p: Peca, cor := Cor.c(186, 84, 76), largura := 2.2) -> void:
	cor = Cor.com(cor, Cor.TECIDO)
	var m := largura / 2
	p.caixa(-m, -0.42, 0.08, m, 0.42, 0.42, cor)
	p.caixa(-m, -0.42, 0.42, m, -0.18, 0.88, cor)
	for lado: float in [-1.0, 1.0]:
		p.caixa(lado * m, -0.42, 0.08, lado * (m - 0.2), 0.42, 0.62, cor)
	var claro := Cor.com(cor.lightened(0.12), Cor.TECIDO)
	p.caixa(-m + 0.22, -0.18, 0.42, -0.02, 0.4, 0.52, claro)
	p.caixa(0.02, -0.18, 0.42, m - 0.22, 0.4, 0.52, claro)
	p.bloqueio(-m, -0.42, m, 0.42, 0.88)

static func planta(p: Peca, altura := 1.5) -> void:
	p.cilindro(0, 0, 0, 0.42, 0.18, 0.25, c(170, 86, 58), 7)
	p.cilindro(0, 0, 0.4, altura * 0.6, 0.03, 0.03, Cor.MADEIRA_ESCURA, 4)
	for t in [[0.0, 0.0, 1.0], [0.2, 0.1, 0.78], [-0.18, 0.12, 0.72], [0.04, -0.2, 0.68]]:
		p.esfera(t[0], t[1], altura * t[2], 0.22, Cor.VERDE, 0.28)
	p.bloqueio(-0.22, -0.22, 0.22, 0.22, altura)

static func estante(p: Peca, largura := 2.0, altura := 2.2) -> void:
	var m := largura / 2
	p.caixa(-m, -0.18, 0, m, -0.14, altura, Cor.MADEIRA_ESCURA)
	for lado: float in [-m, m - 0.05]:
		p.caixa(lado, -0.18, 0, lado + 0.05, 0.18, altura, Cor.MADEIRA_CLARA)
	var n := int(altura / 0.42)
	for i in n + 1:
		var h := i * (altura - 0.04) / n
		p.caixa(-m, -0.18, h, m, 0.18, h + 0.04, Cor.MADEIRA_CLARA)
		if i == n:
			break
		var a := -m + 0.08
		var k := i
		while a < m - 0.2:
			var w := 0.09 + 0.04 * (k % 3)
			if (k * 7 + i) % 11:
				p.caixa(a, -0.13, h + 0.04, a + w * 0.9, 0.12, h + 0.24 + 0.03 * (k % 4), Cor.ROUPAS[(k * 3 + i) % 5].darkened(0.2))
			a += w
			k += 1
	p.bloqueio(-m, -0.18, m, 0.18, altura)

## Mesa retangular com cadeiras dos dois lados.
static func mesa(p: Peca, comprimento := 1.0, largura := 1.0, cor := Cor.MADEIRA_CLARA, pessoas := 0, cadeiras := true) -> void:
	var m := comprimento / 2
	var l := largura / 2
	p.caixa(-m, -l, 0.7, m, l, 0.76, cor)
	for a: float in [-m + 0.1, m - 0.16]:
		for b: float in [-l + 0.1, l - 0.16]:
			p.caixa(a, b, 0, a + 0.06, b + 0.06, 0.7, Cor.MADEIRA_ESCURA)
	p.bloqueio(-m, -l, m, l, 0.76)
	if not cadeiras:
		return
	var lugares := maxi(1, int(comprimento / 0.8))
	var outro := Peca.new(p.andar, p.u, p.v)
	outro.c = -p.c
	outro.s = -p.s
	var n := 0
	for lado: Peca in [p, outro]:
		for i in lugares:
			var a := -m + comprimento * (i + 0.5) / lugares
			if n < pessoas:
				lado.sentar(a, -l - 0.3, n + int(absf(p.u * 3 + p.v)))
				lado.bloqueio(a - 0.3, -l - 0.55, a + 0.3, -l, 1.3)
			else:
				cadeira(lado, a, -l - 0.3)
			n += 1

static func servidor(p: Peca) -> void:
	p.caixa(-0.35, -0.45, 0, 0.35, 0.45, 2.1, c(50, 54, 66, Cor.METAL))
	for i in 9:
		var h := 0.2 + i * 0.2
		p.caixa(-0.3, 0.45, h, 0.3, 0.47, h + 0.13, c(66, 72, 86))
		p.caixa(-0.26, 0.47, h + 0.04, -0.19, 0.48, h + 0.1, c(90, 240, 130), 2)
		p.caixa(-0.15, 0.47, h + 0.04, -0.08, 0.48, h + 0.1, c(250, 190, 70) if i % 3 else c(240, 80, 80), 2)
	p.bloqueio(-0.35, -0.45, 0.35, 0.48, 2.1)

static func cama(p: Peca, cor: Color) -> void:
	p.caixa(-0.75, -1.0, 0.05, 0.75, 1.0, 0.28, Cor.MADEIRA_CLARA)
	p.caixa(-0.72, -0.98, 0.28, 0.72, 0.98, 0.52, Cor.BRANCO)
	p.caixa(-0.74, -0.98, 0.5, 0.74, 0.35, 0.56, Cor.com(cor, Cor.TECIDO))
	for a: float in [-0.36, 0.36]:
		p.caixa(a - 0.28, 0.5, 0.52, a + 0.28, 0.9, 0.64, c(250, 250, 250))
	p.caixa(-0.8, 1.0, 0.05, 0.8, 1.06, 1.05, Cor.MADEIRA_ESCURA)
	p.bloqueio(-0.75, -1.0, 0.75, 1.06, 0.6)

static func esteira(p: Peca) -> void:
	p.caixa(-0.4, -0.9, 0.05, 0.4, 0.8, 0.2, Cor.GRAFITE)
	p.caixa(-0.3, -0.85, 0.2, 0.3, 0.7, 0.22, c(30, 30, 34))
	for a: float in [-0.4, 0.34]:
		p.caixa(a, 0.62, 0.2, a + 0.06, 0.7, 1.2, Cor.ACO)
		p.caixa(a, 0.05, 0.92, a + 0.06, 0.7, 0.98, Cor.ACO)
	p.caixa(-0.4, 0.6, 1.15, 0.4, 0.72, 1.45, Cor.GRAFITE)
	p.caixa(-0.25, 0.59, 1.2, 0.25, 0.6, 1.4, c(110, 230, 150, Cor.TELA), 2)
	p.bloqueio(-0.4, -0.9, 0.4, 0.8, 1.2)

static func balcao(p: Peca, comprimento := 3.0, cor := Cor.MADEIRA_CLARA) -> void:
	var m := comprimento / 2
	p.caixa(-m, -0.3, 0, m, 0.3, 1.0, cor)
	p.caixa(-m - 0.06, -0.36, 1.0, m + 0.06, 0.36, 1.08, c(214, 208, 196, Cor.PEDRA))
	p.bloqueio(-m, -0.36, m, 0.36, 1.08)

static func poltrona(p: Peca, cor := Cor.c(150, 40, 50)) -> void:
	cor = Cor.com(cor, Cor.TECIDO)
	p.caixa(-0.38, -0.35, 0.05, 0.38, 0.35, 0.42, cor)
	p.caixa(-0.38, -0.42, 0.05, 0.38, -0.24, 1.0, cor)
	for lado: float in [-1.0, 1.0]:
		p.caixa(lado * 0.4, -0.2, 0.04, lado * 0.27, 0.37, 0.62, Cor.GRAFITE)
	p.bloqueio(-0.38, -0.42, 0.38, 0.35, 1.0)

static func puff(p: Peca, cor: Color) -> void:
	p.esfera(0, 0, 0.26, 0.5, Cor.com(cor, Cor.TECIDO), 0.32)
	p.bloqueio(-0.4, -0.4, 0.4, 0.4, 0.5)

static func maquina(p: Peca, cor: Color) -> void:
	p.caixa(-0.5, -0.4, 0, 0.5, 0.4, 1.95, Cor.com(cor, Cor.METAL))
	p.caixa(-0.42, 0.4, 0.6, 0.2, 0.42, 1.8, c(190, 220, 230), 2)
	for i in 4:
		for j in 4:
			p.caixa(-0.38 + j * 0.14, 0.42, 0.68 + i * 0.28, -0.29 + j * 0.14, 0.44, 0.84 + i * 0.28, Cor.ROUPAS[(i + j) % 5], 2)
	p.bloqueio(-0.5, -0.4, 0.5, 0.44, 1.95)

static func rede(p: Peca) -> void:
	var tons := [c(232, 120, 80, Cor.TECIDO), c(250, 220, 130, Cor.TECIDO), c(90, 170, 180, Cor.TECIDO)]
	for a: float in [-1.4, 1.4]:
		p.cilindro(a, 0, 0, 1.6, 0.06, 0.06, Cor.MADEIRA_ESCURA)
	for i in 28:
		var a0 := -1.4 + i * 0.1
		var meio := a0 + 0.05
		var h := 0.5 + 0.9 * pow(meio / 1.4, 2)
		var l := 0.42 * (1 - 0.7 * pow(absf(meio / 1.4), 3))
		p.caixa(a0, -l, h, a0 + 0.1, l, h + 0.13, tons[i / 2 % 3])
	p.bloqueio(-1.45, -0.35, 1.45, 0.35, 1.0)

static func banco(p: Peca) -> void:
	for i in 3:
		p.caixa(-0.9, -0.2 + i * 0.16, 0.42, 0.9, -0.08 + i * 0.16, 0.47, Cor.MADEIRA_CLARA)
	for h: float in [0.6, 0.78]:
		p.caixa(-0.9, -0.28, h, 0.9, -0.23, h + 0.13, Cor.MADEIRA_CLARA)
	for a: float in [-0.8, 0.72]:
		p.caixa(a, -0.28, 0, a + 0.08, 0.26, 0.42, Cor.GRAFITE)
		p.caixa(a, -0.3, 0.4, a + 0.08, -0.27, 0.9, Cor.GRAFITE)
	p.bloqueio(-0.9, -0.3, 0.9, 0.28, 0.6)
