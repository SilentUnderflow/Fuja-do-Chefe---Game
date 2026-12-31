class_name Decoracao
extends RefCounted
## A decoração de cada andar. Área livre: u de 0.5 a 18, v de -13.5 a 13.5.
## O corredor (v entre -2 e 2) e a faixa u de 18 a 22 ficam vazios.

static var PISOS := {
	Mundo.TORRE_A: [Cor.c(200, 190, 174, Cor.PISO), Cor.c(110, 122, 140, Cor.CARPETE), Cor.c(134, 112, 134, Cor.CARPETE), Cor.c(160, 124, 90, Cor.MADEIRA),
		Cor.c(120, 130, 136, Cor.PISO), Cor.c(166, 140, 106, Cor.MADEIRA), Cor.c(134, 56, 56, Cor.CARPETE)],
	Mundo.TORRE_B: [Cor.c(176, 136, 98, Cor.MADEIRA), Cor.c(196, 170, 140, Cor.PISO), Cor.c(100, 106, 118, Cor.CONCRETO), Cor.c(150, 108, 76, Cor.MADEIRA),
		Cor.c(184, 192, 206, Cor.PISO), Cor.c(170, 156, 128, Cor.MADEIRA), Cor.c(84, 62, 96, Cor.CARPETE)],
}

static func c(r: float, g: float, b: float, t := 0) -> Color:
	return Cor.c(r, g, b, t)

static func decorar(a: Andar) -> void:
	var nomes := ["recepcao", "escritorio", "call_center", "reunioes", "ti", "rh", "diretoria"] if a.torre == Mundo.TORRE_A \
		else ["cafe", "restaurante", "academia", "arquivo", "colchoes", "coworking", "cinema"]
	new().call(nomes[a.n], a)

func recepcao(a: Andar) -> void:
	Moveis.balcao(a.peca(15.5, 0, 1), 4, Cor.MADEIRA_ESCURA)
	a.caixa(5, -11, 0, 11, -5, 0.01, c(110, 60, 70, Cor.CARPETE), false)
	Moveis.sofa(a.peca(8, -10.5), c(70, 110, 150))
	Moveis.sofa(a.peca(5.2, -8, 3), c(70, 110, 150))
	Moveis.mesa(a.peca(8, -8), 1.2, 0.7, Cor.MADEIRA_CLARA, 0, false)
	for t in [[1.2, -13], [1.2, 13], [1.2, -3], [1.2, 3], [17, 13]]:
		Moveis.planta(a.peca(t[0], t[1]), 1.8)
	Moveis.mesa(a.peca(6, 8), 1.0, 1.0, Cor.MADEIRA_CLARA, 2)
	Moveis.mesa(a.peca(11, 8), 1.0, 1.0)
	a.texto("DIAS SEM COCHILO: 0", 23.84, -3, 2.0, 0.35, Color(0.8, 0.25, 0.2))
	a.soneca("Sofá da recepção", 8, -9.7, 2)

func escritorio(a: Andar) -> void:
	var n := 0
	for u: float in [4.0, 8.0, 12.0]:
		for v: float in [-11.0, -7.5, -4.0, 5.0, 8.5, 12.0]:
			var sua := u == 8.0 and v == -4.0
			Moveis.estacao(a.peca(u, v), n, not sua and n % 4 != 3, c(214, 160, 70) if sua else c(120, 150, 170))
			n += 1
	Moveis.planta(a.peca(1.2, 2.5))
	Moveis.estante(a.peca(16.8, -9, 1))
	Moveis.estante(a.peca(16.8, 9, 1))
	a.computador("carlos", 16, -12.8, 2)
	a.texto("CAFÉ É DIREITO. SONECA NÃO.", 23.84, -3, 2.0, 0.26, Color(0.3, 0.25, 0.2))
	a.soneca("Sua própria mesa", 8, -4.8, 1)

func call_center(a: Andar) -> void:
	var n := 1
	for u in range(3, 16, 2):
		for v: float in [-10.5, -5.0, 5.5, 11.0]:
			Moveis.estacao(a.peca(u, v), n, n % 5 != 0, c(176, 120, 170))
			n += 1
	a.caixa(17.2, 6, 0, 17.3, 12, 2.6, c(70, 60, 90, Cor.TECIDO))
	a.texto("SUA LIGAÇÃO É MUITO", 17.18, 9, 1.75, 0.42)
	a.texto("IMPORTANTE. AGUARDE.", 17.18, 9, 1.2, 0.42)
	Moveis.puff(a.peca(16.5, -12), c(240, 170, 70))
	a.computador("sandra", 16, 13, 0)
	a.soneca("Cantinho do 'aguarde na linha'", 16.5, -11, 2)

func reunioes(a: Andar) -> void:
	var parede := c(196, 184, 160, Cor.PAREDE)
	var T := Predio.TETO
	for l: float in [-1.0, 1.0]:
		a.caixa(2, l * 3, 0, 5, l * 3.1, T, parede)
		a.caixa(6.5, l * 3, 0, 12.5, l * 3.1, T, parede)
		a.caixa(14, l * 3, 0, 17.5, l * 3.1, T, parede)
		a.caixa(9.5, l * 3, 0, 9.6, l * 13.95, T, parede)
		a.caixa(17.4, l * 3, 0, 17.5, l * 13.95, T, parede)
		a.caixa(2, l * 3, 0, 2.1, l * 13.95, T, parede)
	var salas := [[5.8, -8.5, 5], [13.4, -8.5, 0], [5.8, 8.5, 0], [13.4, 8.5, 7]]
	for s in salas:
		var u: float = s[0]
		var v: float = s[1]
		Moveis.mesa(a.peca(u, v, 1), 4, 1.4, Cor.MADEIRA_ESCURA, s[2])
		var l := -1.0 if v < 0 else 1.0
		a.caixa(u - 1.2, l * 13.6, 0.9, u + 1.2, l * 13.7, 2.3, Cor.BRANCO, false)
		for k in 4:
			a.caixa(u - 0.9 + k * 0.5, l * 13.58, 1.1, u - 0.6 + k * 0.5, l * 13.6, 1.4 + 0.2 * k, Cor.ROUPAS[k], false)
	a.texto("ESTA REUNIÃO PODIA SER UM E-MAIL", 23.84, -3, 2.0, 0.24, Color(0.3, 0.25, 0.2))
	a.soneca("Debaixo da mesa de reunião", 13.4, -11.2, 3)

func ti(a: Andar) -> void:
	for u: float in [3.0, 5.5, 8.0]:
		for v: float in [-12.5, -11.7, -10.9, -10.1, -8.0, -7.2, -6.4, -5.6]:
			Moveis.servidor(a.peca(u, v, 1))
	var n := 2
	for u: float in [4.0, 8.0, 12.0]:
		for v: float in [5.5, 9.5]:
			Moveis.estacao(a.peca(u, v), n, n % 3 != 0, c(60, 80, 90))
			n += 1
	var i := 0
	for t in [[13.0, -11.0], [13.6, -11.0], [13.3, -10.4], [15.0, -6.0]]:
		a.caixa(t[0], t[1], 0, t[0] + 0.55, t[1] + 0.5, 0.45 + 0.1 * i, c(170, 128, 82))
		i += 1
	Moveis.puff(a.peca(1.3, -9), c(70, 200, 160))
	a.computador("wesley", 15.8, 12.8, 0)
	a.texto("JÁ TENTOU DESLIGAR E LIGAR?", 23.84, -3, 2.0, 0.26, Color(0.1, 0.5, 0.3))
	a.soneca("Atrás dos servidores quentinhos", 1.4, -8, 3)

func rh(a: Andar) -> void:
	var tons := [c(240, 110, 90), c(90, 170, 220), c(250, 200, 80), c(130, 200, 120)]
	a.caixa(3, -12, 0, 12, -4, 0.01, c(200, 170, 100, Cor.CARPETE), false)
	var i := 0
	for t in [[5, -10], [7.5, -11], [10, -9.5], [6, -6.5], [9.3, -6]]:
		Moveis.puff(a.peca(t[0], t[1]), tons[i % 4])
		i += 1
	var p := a.peca(14.8, -8)          # mesa de pingue-pongue
	p.caixa(-0.8, -1.4, 0.7, 0.8, 1.4, 0.76, c(40, 110, 80))
	p.caixa(-0.85, -0.02, 0.76, 0.85, 0.02, 0.92, Cor.BRANCO)
	p.caixa(-0.5, -1, 0, 0.5, 1, 0.7, Cor.GRAFITE)
	p.bloqueio(-0.8, -1.4, 0.8, 1.4, 0.92)
	for k in 3:
		Moveis.estacao(a.peca(4 + k * 4, 7), k + 1, true, c(230, 150, 130))
	a.caixa(5, 13.7, 1, 12, 13.8, 2.4, c(200, 100, 76), false)
	a.texto("AQUI SOMOS UMA FAMÍLIA", 8.5, 13.68, 1.55, 0.45, Color.WHITE, "norte")
	a.soneca("Puffs da descompressão", 7.6, -8.6, 2)

func diretoria(a: Andar) -> void:
	var ouro := c(210, 170, 80, Cor.METAL)
	var T := Predio.TETO
	a.caixa(12, 3, 0, 12.1, 6.5, T, Cor.MADEIRA_ESCURA)
	a.caixa(12, 8.5, 0, 12.1, 13.95, T, Cor.MADEIRA_ESCURA)
	a.caixa(2, 3, 0, 12.1, 3.1, T, Cor.MADEIRA_ESCURA)
	a.caixa(3, 5, 0, 10.5, 12, 0.01, c(66, 44, 76, Cor.CARPETE), false)
	var p := a.peca(5.5, 8.5, 1)
	p.caixa(-1.3, -0.5, 0, 1.3, 0.5, 0.78, Cor.MADEIRA_ESCURA)
	p.caixa(-1.4, -0.6, 0.78, 1.4, 0.6, 0.85, Cor.MADEIRA_CLARA)
	p.caixa(-0.35, 0.3, 0.85, 0.35, 0.4, 1.0, ouro)
	p.bloqueio(-1.4, -0.6, 1.4, 0.6, 0.85)
	Moveis.poltrona(a.peca(3.6, 8.5, 3), c(60, 44, 50))
	Moveis.estante(a.peca(7, 13.6, 2), 3)
	a.caixa(12.1, 9.6, 1.0, 12.14, 11.6, 2.6, ouro, false)
	a.texto("CHEFE DO ANO", 11.98, 10.6, 1.7, 0.3, Color(1, 0.85, 0.4))
	Moveis.mesa(a.peca(8, -8, 1), 6, 1.6, Cor.MADEIRA_ESCURA)
	for t in [[1.2, -13], [1.2, 13], [16.5, -12.5], [16.5, 12.5]]:
		Moveis.planta(a.peca(t[0], t[1]), 2)
	Moveis.sofa(a.peca(16.6, -7, 1), c(90, 60, 50))
	a.computador("chefe", 10.6, 13, 0)
	a.soneca("A CADEIRA DO CHEFE", 3.6, 9.6, 5)

func cafe(a: Andar) -> void:
	Moveis.balcao(a.peca(14.5, 8, 1), 6)
	a.caixa(16.8, 5, 0, 17.3, 11, 2.2, Cor.MADEIRA_ESCURA)
	for i in 10:
		a.cilindro(16.65, 5.4 + i * 0.55, 1.4, 1.6, 0.08, 0.1, Cor.ROUPAS[i % 5])
	a.caixa(14.3, 6, 1.08, 14.8, 6.8, 1.6, Cor.ACO, false)
	a.texto("CAFÉ BOCEJO", 16.78, 8, 2.35, 0.6, Color(0.95, 0.7, 0.4))
	var i := 0
	for t in [[4, 5], [4, 9.5], [9, 5], [9, 9.5], [4, -5], [4, -10]]:
		Moveis.mesa(a.peca(t[0], t[1]), 0.9, 0.9, Cor.MADEIRA_CLARA, i % 3)
		i += 1
	Moveis.poltrona(a.peca(11, -11), c(120, 80, 60))
	Moveis.poltrona(a.peca(13.5, -11), c(120, 80, 60))
	Moveis.sofa(a.peca(12.2, -5.5, 2), c(92, 120, 90))
	Moveis.planta(a.peca(16.8, -12.5), 2)
	a.soneca("Sofá do Café Bocejo", 12.2, -6.5, 2)

func restaurante(a: Andar) -> void:
	for i in 3:
		for j in 4:
			Moveis.mesa(a.peca(3.5 + i * 4, [-10.5, -6.0, 6.0, 10.5][j]), 1.8, 0.9, Cor.MADEIRA_CLARA, (i + j) % 5)
	Moveis.balcao(a.peca(16.5, -8, 1), 7, Cor.ACO)
	for i in 6:
		a.caixa(16.3, -11 + i, 1.08, 16.8, -10.3 + i, 1.14, Cor.ROUPAS[i % 5], false)
	Moveis.sofa(a.peca(16.6, 9, 1), c(170, 70, 60), 2.8)
	a.texto("HOJE: STROGONOFF", 23.84, -3, 2.0, 0.35, Color(0.5, 0.2, 0.15))
	a.computador("neide", 14.4, -12.9, 2)
	a.soneca("Banco do restaurante pós-almoço", 15.6, 9, 2)

func academia(a: Andar) -> void:
	for v: float in [-12.0, -10.4, -8.8, -7.2, -5.6]:
		Moveis.esteira(a.peca(2.4, v, 1))
	for t in [[8, -10], [8, -6], [12, -10], [12, -6]]:
		var p := a.peca(t[0], t[1])
		p.caixa(-0.18, -0.6, 0.35, 0.18, 0.7, 0.45, c(180, 50, 50))
		p.caixa(-0.8, 0.5, 1.0, 0.8, 0.55, 1.05, Cor.ACO)
		for l: float in [-0.8, 0.65]:
			p.caixa(l, 0.35, 0.85, l + 0.15, 0.7, 1.2, Cor.GRAFITE)
		p.bloqueio(-0.8, -0.6, 0.8, 0.7, 1.1)
	for i in 5:
		a.caixa(2.6 + i * 2, 5, 0, 3.4 + i * 2, 7, 0.03, Cor.com(Cor.ROUPAS[i], Cor.TECIDO), false)
	for i in 6:
		a.esfera(15.5, 5 + i * 0.9, 0.32, 0.32, Cor.ROUPAS[i % 5], 0.32)
	a.bloqueio(15.2, 4.7, 0, 15.8, 9.8, 0.62)
	a.caixa(3, 13.8, 0.3, 14, 13.85, 2.4, c(130, 156, 168), false)
	a.texto("SEM DOR, SEM SONECA", 23.84, -3, 2.0, 0.35, Color(0.8, 0.3, 0.1))
	a.soneca("Colchonete de ioga", 7, 7.6, 2)

func arquivo(a: Andar) -> void:
	for u: float in [3.0, 6.0, 9.0, 12.0]:
		for v: float in [-11.5, -8.5, -5.5]:
			Moveis.estante(a.peca(u, v, 1), 2.6)
			Moveis.estante(a.peca(u + 0.37, v, 3), 2.6)
	for u: float in [4.0, 9.0]:
		Moveis.mesa(a.peca(u, 6), 2.4, 1.1, Cor.MADEIRA_ESCURA, 1)
	for i in 6:
		a.caixa(2 + i * 2, 12.8, 0, 3.2 + i * 2, 13.6, 1.4, Cor.ACO)
		a.caixa(2.2 + i * 2, 12.78, 0.9, 3.0 + i * 2, 12.8, 1.2, Cor.BRANCO, false)
	Moveis.poltrona(a.peca(15.5, -12.5), c(80, 100, 70))
	a.computador("osvaldo", 15.8, 12.9, 0)
	a.texto("SILÊNCIO! TEM GENTE DORMINDO", 23.84, -3, 2.0, 0.26, Color(0.3, 0.2, 0.15))
	a.soneca("Poltrona no fundo do arquivo", 15.5, -11.5, 3)

func colchoes(a: Andar) -> void:
	var tons := [c(96, 140, 206), c(220, 130, 140), c(130, 180, 130), c(230, 190, 100)]
	var i := 0
	for u: float in [3.5, 7.5, 11.5]:
		for v: float in [-10.5, -5.5, 6.0, 11.0]:
			Moveis.cama(a.peca(u, v), tons[i % 4])
			i += 1
	Moveis.balcao(a.peca(16.2, 7, 1), 2.4)
	a.caixa(17.3, -12, 0.8, 17.4, -4, 2.6, c(60, 80, 130))
	a.texto("TESTE GRÁTIS*", 17.28, -8, 1.8, 0.7)
	a.texto("*por 5 minutos", 17.28, -8, 1.2, 0.35)
	a.soneca("Colchão do mostruário", 7.5, -8.2, 4)

func coworking(a: Andar) -> void:
	for u: float in [4.0, 10.0]:
		Moveis.mesa(a.peca(u, -8, 1), 5, 1.4, Cor.MADEIRA_CLARA, 6)
	for i in 3:
		var p := a.peca(4 + i * 4, 6)
		var cor := Cor.com(Cor.ROUPAS[i + 1], Cor.TECIDO)
		p.caixa(-1, 0.9, 0, 1, 1, 2.2, cor)
		for l: float in [-1.0, 0.9]:
			p.caixa(l, -0.6, 0, l + 0.1, 1, 2.2, cor)
		p.bloqueio(-1, 0.9, 1, 1, 2.2)
		p.bloqueio(-1, -0.6, -0.9, 1, 2.2)
		p.bloqueio(0.9, -0.6, 1, 1, 2.2)
		p.caixa(-0.9, 0.5, 0.7, 0.9, 0.9, 0.76, Cor.MADEIRA_CLARA)
	Moveis.rede(a.peca(8, 11))
	for u: float in [5.0, 11.0]:
		Moveis.planta(a.peca(u, 12), 2.1)
	a.computador("kaique", 15.8, 12.8, 0)
	a.texto("NETWORKING? NET-DORMING!", 23.84, -3, 2.0, 0.28, Color(0.2, 0.3, 0.5))
	a.soneca("Rede do coworking 'criativo'", 8, 10.2, 4)

func cinema(a: Andar) -> void:
	a.caixa(2, -13.7, 0.5, 15, -13.6, 3.0, c(206, 212, 226), false, true, 2)
	a.texto("FIM", 8.5, -13.58, 1.3, 1.2, Color(0.1, 0.1, 0.15), "sul")
	a.caixa(1.6, -13.8, 0.3, 15.4, -13.72, 3.2, c(30, 26, 36), false)
	for v: float in [-9.0, -7.4, -5.8, -4.2, 4.0, 5.6, 7.2]:
		for i in 12:
			if i != 6:
				Moveis.poltrona(a.peca(3 + i, v, 2))
	Moveis.balcao(a.peca(16.4, 8, 1), 3, c(190, 50, 50))
	for i in 3:
		a.cilindro(16.4, 7.2 + i * 0.7, 1.08, 1.4, 0.1, 0.15, c(240, 220, 130))
	a.soneca("Última fila do cinema", 9, 8.2, 3)
