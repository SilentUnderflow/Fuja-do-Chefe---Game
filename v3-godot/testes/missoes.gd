extends "res://testes/base.gd"
## Joga todas as missões e zoeiras até zerar, mais os três climas.

func passar(seg: float) -> void:
	for i in int(seg / 0.03):
		j.passo(0.03)

func testar() -> void:
	for tecla in [KEY_1, KEY_3, KEY_2]:
		j.apertar(tecla)
	conferir(j.clima.atual == 1, "escolher clima no início")
	j.apertar(KEY_ENTER)
	conferir(j.fase == j.JOGANDO, "começar")
	j.chefe.espera = 1e9
	# chuva: não dorme fora
	j.jogador.pos = j.predio.sonecas[-1].pos
	j.teclas[KEY_SPACE] = true
	passar(1)
	conferir(not j.jogador.dormindo, "chuva não deixa dormir no jardim")
	j.teclas.clear()
	j.clima.proximo_apagao = 0.1
	passar(0.3)
	conferir(j.clima.apagao > 0 and j.chefe.visao == 6.0, "apagão diminui a visão do chefe")
	j.clima.restante = 0.05
	passar(0.3)
	conferir(j.clima.atual != 1, "clima muda sozinho")
	# elevador
	j.jogador.pos = Mundo.elevador(1, 0)
	j.apertar(KEY_E)
	j.apertar(KEY_5)
	passar(2)
	conferir(Mundo.andar_em(j.jogador.pos.z) == 4 and j.fase == j.JOGANDO, "elevador leva ao 5º")
	# missões
	for m in j.missoes.lista:
		j.jogador.sono = 10
		j.jogador.pos = m.pessoa.pos
		j.apertar(KEY_E)
		conferir(j.fase == j.DIALOGO and m.itens.size() == 3, "aceitar " + m.dados.titulo)
		j.apertar(KEY_E)
		for i in m.itens:
			j.jogador.pos = i.pos
			passar(0.1)
		conferir(j.missoes.progresso(m) == 3, "juntar itens " + m.dados.titulo)
		j.jogador.pos = m.pessoa.pos
		j.apertar(KEY_E)
		conferir(m.estado == Missoes.FEITA and j.jogador.efeitos.has(m.dados.efeito), "entregar " + m.dados.titulo)
		j.apertar(KEY_E)
	# computadores
	var n := 0
	for id in j.predio.computadores:
		j.jogador.sono = 10
		j.jogador.pos = j.predio.computadores[id].pos
		j.apertar(KEY_E)
		conferir(j.fase == j.COMPUTADOR, "abrir computador " + id)
		j.apertar(KEY_1 + n % 3)
		for k in 60:
			if j.fase == j.DIGITANDO:
				j.apertar(KEY_J)
		conferir(j.missoes.zoados.has(id), "enviar zoeira " + id)
		j.jogador.pos = Vector3(0, -27, 0) if id != "x" else Vector3.ZERO
		passar(7)
		conferir(j.chefe.estado == Chefe.FURIOSO or j.chefe.estado == Chefe.BRIGANDO, "chefe vai brigar " + id)
		var brigou := false
		for k in 60:
			j.jogador.sono = 10
			passar(1)
			brigou = brigou or j.chefe.estado == Chefe.BRIGANDO
			if j.chefe.estado == Chefe.FORA:
				break
		conferir(brigou, "briga aconteceu " + id)
		conferir(j.chefe.estado == Chefe.FORA or j.fase == j.FIM, "chefe foi embora " + id)
		j.chefe.espera = 1e9
		n += 1
	passar(1)
	conferir(j.fase == j.FIM and j.hud.titulo.text.contains("ZEROU"), "zerar o jogo")
	j.recorde = 0
	# reinício limpa tudo
	j.apertar(KEY_R)
	conferir(j.fase == j.INICIO and j.missoes.zoados.is_empty() and j.jogador.efeitos.is_empty() and j.jogador.pontos == 0, "reiniciar")
	j.apertar(KEY_ENTER)
	# pego digitando
	j.jogador.pos = j.predio.computadores.neide.pos
	j.apertar(KEY_E)
	j.apertar(KEY_1)
	j.chefe._mudar(Chefe.PATRULHA)
	j.chefe.pos = j.jogador.pos + Vector3(0, 3, 0)
	j.chefe.direcao = PI
	j.chefe.parado = 5
	passar(4)
	conferir(j.fase == j.FIM and j.hud.titulo.text.contains("FLAGRA"), "pego no computador")
	# desmaio
	j.apertar(KEY_R)
	j.apertar(KEY_ENTER)
	j.jogador.sono = 99.9
	passar(1)
	conferir(j.fase == j.FIM and j.hud.titulo.text.contains("SONO"), "desmaio")
