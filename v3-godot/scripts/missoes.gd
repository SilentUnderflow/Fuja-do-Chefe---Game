class_name Missoes
extends Node3D
## Missões de achar itens e computadores para zoar o chefe.

enum {NOVA, ATIVA, FEITA}
const EFEITOS := {"cafe": "chefe mais lento", "radio": "aviso antes de o chefe chegar", "hacker": "digita 2x mais rápido",
	"soneca": "descansa 50% mais rápido", "silencio": "chefe demora a notar", "cinema": "sonecas valem 50% mais"}
const PREMIO_MISSAO := 500
const PREMIO_ZOEIRA := 300

var mundo: Mundo
var predio: Predio
var lista: Array[Dictionary] = []
var zoados := {}               ## computadores já usados
var tempo := 0.0
var folha_icones: Texture2D = load("res://arte/icones.png")

func montar() -> void:
	for dados: Dictionary in Textos.MISSOES:
		var p := Pessoa.criar(self, dados.folha, 8, predio.luz)
		p.pos = Mundo.ponto(dados.torre, dados.lugar[0], dados.lugar[1], Mundo.z_andar(dados.andar))
		p.direcao = -PI / 2 * dados.torre + PI
		lista.append({"dados": dados, "estado": NOVA, "pessoa": p, "itens": []})
	for id: String in predio.computadores:
		var pc: Dictionary = predio.computadores[id]
		pc.id = id
		var l := Label3D.new()
		l.font = Predio.fonte
		l.font_size = 48
		l.pixel_size = 0.008
		l.outline_size = 14
		l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		l.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		l.visibility_range_end = 16.0
		l.text = ">_ ZOAR"
		l.modulate = Color(0.45, 1.0, 0.6)
		l.position = Malha.g(pc.pos + Vector3(0, 0, 1.75))
		add_child(l)
		pc.placa = l

func reiniciar() -> void:
	zoados.clear()
	for m in lista:
		m.estado = NOVA
		for i: Dictionary in m.itens:
			i.no.queue_free()
		m.itens.clear()

func progresso(m: Dictionary) -> int:
	return m.itens.filter(func(i: Dictionary) -> bool: return i.pego).size()

func feitas() -> int:
	return lista.filter(func(m: Dictionary) -> bool: return m.estado == FEITA).size()

func tudo_feito() -> bool:
	return feitas() == lista.size() and zoados.size() == Textos.ZOEIRAS.size()

func pessoa_perto(p: Vector3) -> Dictionary:
	for m in lista:
		if p.distance_to(m.pessoa.pos) < 2.0:
			return m
	return {}

func computador_perto(p: Vector3) -> Dictionary:
	for id: String in predio.computadores:
		if not zoados.has(id) and p.distance_to(predio.computadores[id].pos) < 1.4:
			return predio.computadores[id]
	return {}

## Conversa com quem pediu a missão. Devolve [frase, recebeu_premio].
func conversar(m: Dictionary, j: Jogador) -> Array:
	if m.estado == NOVA:
		m.estado = ATIVA
		for t: Array in m.dados.itens:
			_espalhar(m, t)
		return [m.dados.pedido, false]
	if m.estado == ATIVA and progresso(m) == m.itens.size():
		m.estado = FEITA
		j.efeitos[m.dados.efeito] = true
		j.pontos += PREMIO_MISSAO
		return [m.dados.fim, true]
	if m.estado == ATIVA:
		return [m.dados.espera, false]
	return ["Valeu pela força! Agora vai lá dormir, você merece.", false]

## Sorteia um canto do andar em que dê para chegar a pé.
func _espalhar(m: Dictionary, t: Array) -> void:
	var elevador := Mundo.elevador(t[2], t[3])
	var p := elevador
	for tentativa in 60:
		var q := Mundo.ponto(t[2], randf_range(0.8, 17.5), randf_range(-13, 13), Mundo.z_andar(t[3]))
		var grade := mundo.grade(Mundo.nivel(q))
		q = Vector3(grade.centro(grade.celula(q)).x, grade.centro(grade.celula(q)).y, q.z)
		if mundo.bloqueado(q) or Mundo.torre_em(q) != t[2] or q.distance_to(elevador) < 7.0:
			continue
		var rota := mundo.caminho(elevador, q)
		if rota.is_empty() or Vector2(rota[-1].x - q.x, rota[-1].y - q.y).length() > 0.6:
			continue
		p = q
		break
	var s := Sprite3D.new()
	var atlas := AtlasTexture.new()
	atlas.atlas = folha_icones
	atlas.region = Rect2(t[1] * 24, 0, 24, 24)
	s.texture = atlas
	s.pixel_size = 0.022
	s.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	s.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	s.visibility_range_end = 20.0
	add_child(s)
	m.itens.append({"nome": t[0], "torre": t[2], "andar": t[3], "pos": p, "no": s, "pego": false})

## Anima tudo e devolve o item que o jogador acabou de pegar, se houver.
func atualizar(dt: float, j: Vector3) -> Dictionary:
	tempo += dt
	var achado := {}
	for m in lista:
		var p: Pessoa = m.pessoa
		if absf(p.pos.z - j.z) < 5.0:
			if p.pos.distance_to(j) < 5.0:
				p.direcao = lerp_angle(p.direcao, atan2(-(j.x - p.pos.x), j.y - p.pos.y), minf(1.0, dt * 6))
			p.mostrar(p.passada(dt, 0))
			var pronta: bool = m.estado == ATIVA and progresso(m) == m.itens.size()
			var sinal: String = "!" if m.estado == NOVA else ("?" if pronta else "")
			p.rotular((sinal + "\n" if sinal else "") + m.dados.quem, Color(1, 0.85, 0.3) if sinal else Color(0.8, 0.8, 0.85))
		p.visible = absf(p.pos.z - j.z) < 5.0
		for i: Dictionary in m.itens:
			if i.pego:
				continue
			i.no.position = Malha.g(i.pos + Vector3(0, 0, 0.7 + sin(tempo * 3.0) * 0.1))
			if i.pos.distance_to(j) < 1.1:
				i.pego = true
				i.no.visible = false
				achado = {"item": i, "missao": m}
	for id: String in predio.computadores:
		var pc: Dictionary = predio.computadores[id]
		pc.placa.visible = not zoados.has(id) and absf(pc.pos.z - j.z) < 2.5 and fmod(tempo, 1.0) < 0.75
	return achado

func resumo() -> String:
	var r: Array[String] = []
	for m in lista:
		if m.estado != ATIVA:
			continue
		if progresso(m) == m.itens.size():
			r.append("* %s: volte até %s" % [m.dados.titulo, m.dados.quem])
			continue
		r.append("* %s (%d/%d)" % [m.dados.titulo, progresso(m), m.itens.size()])
		for i: Dictionary in m.itens:
			if not i.pego:
				r.append("   %s: %s, %dº" % [i.nome, Predio.NOMES_TORRE[i.torre], i.andar + 1])
	return "\n".join(r)

func diario() -> String:
	var r: Array[String] = ["QUEM PRECISA DE AJUDA"]
	for m in lista:
		var d: Dictionary = m.dados
		var situacao: String = ["falar com %s" % d.quem, "%d de %d itens" % [progresso(m), m.itens.size()], "feita: " + EFEITOS[d.efeito]][m.estado]
		r.append("%s  %s, %dº andar  -  %s" % ["[x]" if m.estado == FEITA else "[ ]", Predio.NOMES_TORRE[d.torre], d.andar + 1, d.titulo + " (" + situacao + ")"])
	r.append("\nCOMPUTADORES PARA ZOAR O CHEFE")
	for id: String in Textos.ZOEIRAS:
		var pc: Dictionary = predio.computadores[id]
		r.append("%s  %s, %dº andar  -  %s" % ["[x]" if zoados.has(id) else "[ ]", Predio.NOMES_TORRE[pc.torre], pc.andar + 1, Textos.ZOEIRAS[id].dono])
	return "\n".join(r)
