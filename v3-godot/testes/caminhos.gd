extends "res://testes/base.gd"
## Tudo que o jogador precisa alcançar dá para alcançar a pé?

func testar() -> void:
	var m: Mundo = j.mundo
	for torre: int in [-1, 1]:
		var baixo := Mundo.elevador(torre, 0)
		var topo := Mundo.elevador(torre, 6)
		conferir(seguir(baixo, m.caminho(baixo, topo)).distance_to(topo) < 0.8, "subir a escada %d" % torre)
		conferir(seguir(topo, m.caminho(topo, baixo)).distance_to(baixo) < 0.8, "descer a escada %d" % torre)
		for n in 7:
			conferir(not m.bloqueado(Mundo.elevador(torre, n)), "elevador livre %d %d" % [torre, n])
	for s in j.predio.sonecas:
		_ir(s.pos, "soneca " + s.nome, 0.8)
	for id in j.predio.computadores:
		_ir(j.predio.computadores[id].pos, "computador " + id, 0.8)
	for mi in j.missoes.lista:
		_ir(mi.pessoa.pos, "pessoa " + mi.dados.quem, 0.8)
	for vez in 5:                          # itens sorteados em 5 partidas
		j.missoes.reiniciar()
		for mi in j.missoes.lista:
			j.missoes.conversar(mi, j.jogador)
			for i in mi.itens:
				conferir(i.pos.distance_to(Mundo.elevador(i.torre, i.andar)) > 5, "item longe do elevador " + i.nome)
				_ir(i.pos, "item %s %d %d" % [i.nome, i.torre, i.andar], 0.9)

func _ir(p: Vector3, nome: String, folga: float) -> void:
	var torre := Mundo.torre_em(p)
	var origem := Mundo.elevador(torre, Mundo.andar_em(p.z)) if torre else Vector3(0, -27, 0)
	var c: Array[Vector3] = j.mundo.caminho(origem, p)
	conferir(not c.is_empty() and seguir(origem, c).distance_to(p) < folga, nome)
	conferir(not j.mundo.bloqueado(p), nome + " (livre)")
