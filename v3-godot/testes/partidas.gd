extends "res://testes/base.gd"
## Partidas simuladas, uma em cada clima, com um robô dorminhoco e um cuidadoso.

func testar() -> void:
	for clima in 3:
		for cuidadoso in [false, true]:
			j._novo_jogo()
			j.clima.mudar(clima, true)
			j.clima.restante = 1e9
			j._entrar(j.JOGANDO)
			var s = j.predio.sonecas[4 + clima * 3]
			j.jogador.pos = s.pos
			var t := 0.0
			var pior := 0
			while j.fase == j.JOGANDO and t < 150.0:
				var c = j.chefe
				var perigo: bool = c.presente() and c.pos.distance_to(j.jogador.pos) < 25 and c.estado != Chefe.BRIGANDO
				if cuidadoso and perigo:
					j.teclas.erase(KEY_SPACE)
				else:
					j.teclas[KEY_SPACE] = true
				var a := Time.get_ticks_usec()
				j.passo(0.033)
				pior = maxi(pior, Time.get_ticks_usec() - a)
				t += 0.033
			print("%-12s %-10s durou %5.1f s, %5d pontos, fim: %s, pior quadro %.1f ms" % [Clima.TIPOS[clima].nome, "cuidadoso" if cuidadoso else "dorminhoco",
				t, j.jogador.pontos, j.hud.titulo.text if j.fase == j.FIM else "sobreviveu", pior / 1000.0])
			conferir(cuidadoso or j.fase == j.FIM, "dorminhoco é pego em " + Clima.TIPOS[clima].nome)
			j.teclas.clear()
