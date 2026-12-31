extends Node
## Fuja do Chefe: durma no trabalho sem ser pego.
## Este é o arquivo principal: monta tudo, lê o teclado e controla as fases.

signal pronto

## A imagem 3D é desenhada 3 vezes menor e ampliada sem suavizar.
## 2 = mais nítido e mais pesado; 4 = mais "quadradão" e mais leve.
const ESCALA := 3
const SENSIBILIDADE := 0.0022
const ARQUIVO := "user://recorde.json"
const DURACAO_ELEVADOR := 1.4
const AJUDA := "WASD andar     SHIFT correr     MOUSE olhar\nESPAÇO (segurar) dormir     E interagir\nTAB missões     V trocar câmera     ESC pausar"

enum {CARREGANDO, INICIO, JOGANDO, ELEVADOR, DIALOGO, COMPUTADOR, DIGITANDO, DIARIO, PAUSA, FIM}

var fase := CARREGANDO
var automatico := true         ## os testes desligam para controlar o tempo
var teclas := {}
var tela: SubViewportContainer
var janela3d: SubViewport
var efeito := ShaderMaterial.new()
var camera := Camera3D.new()
var mundo := Mundo.new()
var luz := Luz.new()
var predio := Predio.new()
var jardim := Jardim.new()
var clima := Clima.new()
var missoes := Missoes.new()
var hud := Hud.new()
var sons := Sons.new()
var jogador: Jogador
var chefe: Chefe
var boneco: Pessoa
var boneco_chefe: Pessoa
var vitima: Pessoa             ## o dono do computador, levando bronca
var pedestres: Array[Dictionary] = []
var zzz: Array[Label3D] = []
var recorde := 0
var tempo := 0.0
var primeira_pessoa := false
var viagem := -1.0             ## tempo dentro do elevador; -1 = fora dele
var destino := 0
var altura := 1.5
var distancia := 2.9
var passo_j := 0.0
var passo_c := 0.0
var susto := 0.0
var pc := {}                   ## computador em uso
var mensagem: Array = []
var letras := 0.0
var correio: Array[Dictionary] = []      ## coisas que acontecem daqui a pouco

func _ready() -> void:
	get_tree().auto_accept_quit = true
	_montar_tela()
	hud.mostrar_painel("FUJA DO CHEFE", "Montando o prédio...", "")
	hud.atualizar(0, Jogador.new(Vector3.ZERO), false)
	await get_tree().process_frame
	await get_tree().process_frame
	await _montar_mundo()
	recorde = _ler_recorde()
	_novo_jogo()
	clima.mudar(0, true)
	_abrir_inicio()
	pronto.emit()

# ---------- montagem ----------
func _montar_tela() -> void:
	tela = SubViewportContainer.new()
	tela.set_anchors_preset(Control.PRESET_FULL_RECT)
	tela.stretch = true
	tela.stretch_shrink = ESCALA
	tela.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	tela.mouse_filter = Control.MOUSE_FILTER_IGNORE
	efeito.shader = load("res://shaders/tela.gdshader")
	tela.material = efeito
	add_child(tela)
	janela3d = SubViewport.new()
	janela3d.msaa_3d = Viewport.MSAA_DISABLED
	janela3d.handle_input_locally = false
	janela3d.positional_shadow_atlas_size = 0
	tela.add_child(janela3d)
	camera.fov = 68
	camera.near = 0.08
	camera.far = 220
	janela3d.add_child(camera)
	add_child(hud)
	add_child(sons)

func _materiais() -> Dictionary:
	var img: Image = load("res://arte/texturas.png").get_image()
	img.convert(Image.FORMAT_RGBA8)
	var camadas: Array[Image] = []
	for i in img.get_height() / 64:
		var c := img.get_region(Rect2i(0, i * 64, 64, 64))
		c.generate_mipmaps()
		camadas.append(c)
	var texturas := Texture2DArray.new()
	texturas.create_from_images(camadas)
	var r := {}
	for nome: String in ["mundo", "vidro", "agua"]:
		r[nome] = ShaderMaterial.new()
		r[nome].shader = load("res://shaders/%s.gdshader" % nome)
	r.mundo.set_shader_parameter("texturas", texturas)
	r.agua.set_shader_parameter("textura", load("res://arte/agua.png"))
	r.sentados = ShaderMaterial.new()
	r.sentados.shader = Pessoa.shader
	r.sentados.set_shader_parameter("folha", load("res://arte/sentados.png"))
	r.sentados.set_shader_parameter("linhas", 14)
	return r

func _montar_mundo() -> void:
	for t in Jardim.POSTES:
		luz.postes.append(Vector2(t[0], t[1]))
	var materiais := _materiais()
	predio.mundo = mundo
	predio.luz = luz
	predio.materiais = materiais
	janela3d.add_child(predio)
	for n in Mundo.ANDARES:
		for torre: int in [Mundo.TORRE_A, Mundo.TORRE_B]:
			predio.montar_andar(torre, n)
		hud.texto.text = "Montando o prédio...  %dº andar" % (n + 1)
		await get_tree().process_frame
	predio.terminar()
	hud.texto.text = "Regando o jardim..."
	await get_tree().process_frame
	jardim.mundo = mundo
	jardim.luz = luz
	jardim.materiais = materiais
	jardim.sonecas = predio.sonecas
	janela3d.add_child(jardim)
	jardim.montar()
	janela3d.add_child(clima)
	missoes.mundo = mundo
	missoes.predio = predio
	janela3d.add_child(missoes)
	missoes.montar()
	boneco = Pessoa.criar(janela3d, "jogador", 18, luz)
	boneco_chefe = Pessoa.criar(janela3d, "chefe", 16, luz)
	vitima = Pessoa.criar(janela3d, "npc6", 8, luz)
	vitima.hide()
	for s in predio.sonecas:
		var l := Label3D.new()
		l.text = "Zzz"
		l.font = Predio.fonte
		l.font_size = 64
		l.pixel_size = 0.009
		l.outline_size = 16
		l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		l.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		janela3d.add_child(l)
		zzz.append(l)
	_criar_pedestres()
	for n in Mundo.ANDARES:             # caminhos prontos antes de o chefe precisar
		for torre: int in [Mundo.TORRE_A, Mundo.TORRE_B]:
			mundo.grade(Vector2i(torre, n) if n else Vector2i.ZERO)

func _criar_pedestres() -> void:
	var rotas := [[1.3, [[12, 1.2], [19, 1.2], [19, 12], [18.6, 1.2], [12, 1.2], [8.6, 8.6], [1, 12], [8.6, 8.6]]],
		[1.5, [[-12, -1], [-18.8, -1], [-18.8, -14], [-18.8, -1], [-12, -1], [-8.6, -8.6]]],
		[1.1, [[1, 12], [1, 20], [4, 21.5], [1, 20], [1, 12], [-8.6, 8.6], [-12, 0], [-8.6, 8.6]]],
		[1.6, [[5, -13], [5, -28]]]]
	for i in 4:
		var p := Pessoa.criar(janela3d, "npc%d" % [3, 2, 4, 6][i], 8, luz)
		p.pos = Vector3(rotas[i][1][0][0], rotas[i][1][0][1], 0.05)
		pedestres.append({"p": p, "vel": rotas[i][0], "rota": rotas[i][1], "n": 1})

func _ler_recorde() -> int:
	var f := FileAccess.open(ARQUIVO, FileAccess.READ)
	if f == null:
		return 0
	var d: Variant = JSON.parse_string(f.get_as_text())
	return int(d.get("recorde", 0)) if d is Dictionary else 0

func _salvar_recorde() -> void:
	if not automatico:                 # os testes não mexem no seu recorde
		return
	var f := FileAccess.open(ARQUIVO, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify({"recorde": recorde}))

func _novo_jogo() -> void:
	jogador = Jogador.new(Vector3(0, -27, 0))
	chefe = Chefe.new(mundo)
	missoes.reiniciar()
	for s in predio.sonecas:
		s.descoberto = false
	correio.clear()
	vitima.hide()
	viagem = -1.0
	pc = {}
	teclas.clear()
	hud.avisar("", 0)
	hud.tempo_celular = 0.0

# ---------- fases ----------
func _entrar(nova: int) -> void:
	fase = nova
	var olhando := fase in [JOGANDO, DIGITANDO]
	if DisplayServer.get_name() != "headless" and automatico:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if olhando else Input.MOUSE_MODE_VISIBLE
	if fase == JOGANDO:
		hud.painel.hide()

func _abrir_inicio() -> void:
	_entrar(INICIO)
	var opcoes: Array[String] = []
	for i in 3:
		opcoes.append(("> %d %s <" if i == clima.atual else "  %d %s  ") % [i + 1, Clima.TIPOS[i].nome])
	hud.mostrar_painel("FUJA DO CHEFE", "Você trabalha no Edifício Cochilo e só quer dormir.\nAche lugares para tirar soneca, ajude os colegas e zoe o chefe usando o computador dos outros.\n\nOuviu o DING do elevador? Ele chegou. Se ele vir você dormindo, CORRA!\nE não deixe a barra de sono encher.\n\n"
		+ AJUDA + "\n\nClima:  " + "   ".join(opcoes), "1, 2 ou 3 escolhe o clima      ENTER começa      Q sai")

func pausar() -> void:
	_entrar(PAUSA)
	hud.mostrar_painel("PAUSA", AJUDA + "\n\nProcure os \"Zzz\" para dormir, quem tem \"!\" para pegar missões\ne as telas \">_ ZOAR\" para aprontar com o chefe.", "ESC volta      Q sai do jogo")

func terminar(t: String, frase: String) -> void:
	_entrar(FIM)
	var p := int(jogador.pontos)
	var r := "Você fez %d pontos" % p
	if p > recorde:
		recorde = p
		_salvar_recorde()
		r += "  -  NOVO RECORDE!"
	var achados := predio.sonecas.filter(func(s: Dictionary) -> bool: return s.descoberto).size()
	hud.celular.hide()
	hud.mostrar_painel(t, "\"%s\"\n\n%s\nSonecas: %d de %d     Missões: %d de %d     Zoeiras: %d de %d" % [frase, r, achados, predio.sonecas.size(),
		missoes.feitas(), missoes.lista.size(), missoes.zoados.size(), Textos.ZOEIRAS.size()], "R joga de novo      Q sai")

func _notification(o_que: int) -> void:
	if o_que == NOTIFICATION_APPLICATION_FOCUS_OUT and automatico:
		teclas.clear()
		if fase == JOGANDO:
			pausar()

func _input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		olhar(e.relative)
	elif e is InputEventKey:
		var k: int = e.physical_keycode if e.physical_keycode else e.keycode
		if e.pressed:
			teclas[k] = true
			if not e.echo:
				apertar(k)
		else:
			teclas.erase(k)

func olhar(d: Vector2) -> void:
	var s := SENSIBILIDADE * (0.35 if jogador.dormindo else 1.0)
	jogador.direcao = wrapf(jogador.direcao - d.x * s, -PI, PI)
	jogador.inclinacao = clampf(jogador.inclinacao - d.y * s, -1.2, 1.2)

func apertar(k: int) -> void:
	var numero := k - KEY_0 if k >= KEY_1 and k <= KEY_7 else (k - KEY_KP_0 if k >= KEY_KP_1 and k <= KEY_KP_7 else 0)
	var ok := k in [KEY_ENTER, KEY_KP_ENTER]
	match fase:
		INICIO:
			if numero in [1, 2, 3]:
				clima.mudar(numero - 1, true)
				_abrir_inicio()
			elif ok:
				clima.mudar(clima.atual, true)
				_entrar(JOGANDO)
				hud.avisar("%s. %s" % [clima.tipo().nome, clima.tipo().dica], 5)
			elif k == KEY_Q:
				get_tree().quit()
		JOGANDO:
			if k == KEY_ESCAPE:
				pausar()
			elif k == KEY_E:
				_interagir()
			elif k == KEY_V:
				primeira_pessoa = not primeira_pessoa
			elif k == KEY_TAB:
				_entrar(DIARIO)
				hud.mostrar_painel("MISSÕES", missoes.diario(), "TAB volta", true)
		ELEVADOR:
			if numero:
				_entrar(JOGANDO)
				if numero - 1 != Mundo.andar_em(jogador.pos.z):
					destino = numero - 1
					viagem = 0.0
			elif k in [KEY_E, KEY_ESCAPE]:
				_entrar(JOGANDO)
		DIALOGO:
			if ok or k in [KEY_E, KEY_ESCAPE]:
				_entrar(JOGANDO)
				if missoes.tudo_feito():
					_zerar()
		DIARIO:
			if k in [KEY_TAB, KEY_ESCAPE, KEY_E]:
				_entrar(JOGANDO)
		COMPUTADOR:
			if numero in [1, 2, 3]:
				mensagem = Textos.ZOEIRAS[pc.id].mensagens[numero - 1]
				letras = 0.0
				_entrar(DIGITANDO)
				_mostrar_digitacao()
			elif k in [KEY_E, KEY_ESCAPE]:
				_largar_computador()
		DIGITANDO:
			if k == KEY_ESCAPE:
				_largar_computador()
			else:
				_digitar()
		PAUSA:
			if ok or k == KEY_ESCAPE:
				_entrar(JOGANDO)
			elif k == KEY_Q:
				get_tree().quit()
		FIM:
			if ok or k == KEY_R:
				_novo_jogo()
				_abrir_inicio()
			elif k == KEY_Q:
				get_tree().quit()

# ---------- interações ----------
func no_elevador() -> bool:
	var torre := Mundo.torre_em(jogador.pos)
	return torre != 0 and jogador.pos.distance_to(Mundo.elevador(torre, Mundo.andar_em(jogador.pos.z))) < 1.7

func _interagir() -> void:
	if viagem >= 0.0 or jogador.dormindo:
		return
	var m := missoes.pessoa_perto(jogador.pos)
	var c := missoes.computador_perto(jogador.pos)
	if m:
		var r := missoes.conversar(m, jogador)
		_entrar(DIALOGO)
		var extra := ""
		if r[1]:
			sons.tocar("premio", 0.8)
			extra = "\n\n+%d pontos! Vantagem: %s." % [Missoes.PREMIO_MISSAO, Missoes.EFEITOS[m.dados.efeito]]
		hud.mostrar_painel(m.dados.quem, r[0] + extra, "E continua")
	elif c:
		if chefe.estado in [Chefe.PERSEGUE, Chefe.FURIOSO, Chefe.BRIGANDO] or not correio.is_empty():
			hud.avisar("Agora não! Espere o chefe se acalmar.")
			return
		pc = c
		jogador.digitando = true
		jogador.corpo = 0.0 if c.pos.y > 0 else PI
		_entrar(COMPUTADOR)
		var z: Dictionary = Textos.ZOEIRAS[pc.id]
		var linhas := ""
		for i in 3:
			linhas += "%d)  %s\n\n" % [i + 1, z.mensagens[i][0]]
		hud.mostrar_painel("Computador: " + z.dono, "Para: CHEFE\n\n" + linhas.strip_edges(), "1, 2 ou 3 escolhe a zoeira      ESC desiste", true)
	elif no_elevador():
		_entrar(ELEVADOR)
		var torre := Mundo.torre_em(jogador.pos)
		var aqui := Mundo.andar_em(jogador.pos.z)
		var linhas: Array[String] = []
		for n in Mundo.ANDARES:
			linhas.append("%d  -  %s%s" % [n + 1, Predio.NOMES_ANDAR[torre][n], "   (você está aqui)" if n == aqui else ""])
		hud.mostrar_painel(Predio.NOMES_TORRE[torre].to_upper(), "\n".join(linhas), "Aperte de 1 a 7      E cancela")

func _largar_computador() -> void:
	jogador.digitando = false
	pc = {}
	_entrar(JOGANDO)

func _mostrar_digitacao() -> void:
	var n := int(letras)
	hud.mostrar_painel("De: " + Textos.ZOEIRAS[pc.id].dono, "Para: CHEFE\n\n" + mensagem[0].left(n) + "_", "APERTE QUALQUER TECLA, RÁPIDO!      ESC desiste", true)

func _digitar() -> void:
	letras += 6.0 if jogador.efeitos.has("hacker") else 3.0
	sons.tocar("tecla", 0.5)
	if letras < mensagem[0].length():
		_mostrar_digitacao()
		return
	var alvo := pc
	var z: Dictionary = Textos.ZOEIRAS[alvo.id]
	missoes.zoados[alvo.id] = true
	jogador.pontos += Missoes.PREMIO_ZOEIRA
	_largar_computador()
	sons.tocar("mensagem", 0.8)
	hud.avisar("Zoeira enviada! +%d pontos" % Missoes.PREMIO_ZOEIRA)
	var enviada := "%s:\n%s" % [z.dono, mensagem[0]]
	hud.celular_mostrar(enviada, 9)
	correio.append({"em": 2.6, "o_que": "resposta", "texto": enviada + "\n\nCHEFE:\n" + mensagem[1]})
	correio.append({"em": 5.5, "o_que": "furia", "pc": alvo})

func _entregar_correio(dt: float) -> void:
	for c in correio.duplicate():
		c.em -= dt
		if c.em > 0.0:
			continue
		if c.o_que == "resposta":
			sons.tocar("mensagem", 0.8)
			sons.tocar("grito", 0.35)
			hud.celular_mostrar(c.texto, 7)
		elif chefe.estado == Chefe.PERSEGUE:
			continue                       # primeiro ele termina de correr atrás de você
		else:
			chefe.enfurecer(c.pc)
		correio.erase(c)

func _zerar() -> void:
	sons.tocar("premio")
	terminar("VOCÊ ZEROU O EXPEDIENTE!", "Todos os colegas felizes, todos os computadores zoados. O chefe pediu férias.")

# ---------- laço do jogo ----------
func _process(dt: float) -> void:
	if automatico and fase != CARREGANDO:
		passo(minf(dt, 0.05))

## Avança o jogo inteiro em dt segundos.
func passo(dt: float) -> void:
	tempo += dt
	if fase in [JOGANDO, ELEVADOR, COMPUTADOR, DIGITANDO]:
		_simular(dt)
	if fase != PAUSA:
		jardim.atualizar(dt, jogador.pos)
		_andar_pedestres(dt)
	_desenhar(dt)

func _simular(dt: float) -> void:
	var j := jogador
	var comando := Vector2.ZERO
	if fase == JOGANDO and viagem < 0.0:
		comando.y = float(_tecla(KEY_W, KEY_UP)) - float(_tecla(KEY_S, KEY_DOWN))
		comando.x = float(_tecla(KEY_D, KEY_RIGHT)) - float(_tecla(KEY_A, KEY_LEFT))
	var dormir: bool = teclas.has(KEY_SPACE) and fase == JOGANDO and viagem < 0.0
	if dormir and clima.atual == 1 and Mundo.torre_em(j.pos) == 0:
		dormir = false
		hud.avisar("Com essa chuva não dá para dormir aqui fora!", 1.0)
	var antes := j.pos
	j.achar_lugar(predio.sonecas)
	var novo := j.atualizar(dt, mundo, comando, teclas.has(KEY_SHIFT), dormir, chefe.dificuldade(), clima)
	if jardim.bate_no_carro(j.pos) and not jardim.bate_no_carro(antes):
		j.pos = antes
	if novo:
		sons.tocar("premio", 0.7)
		hud.avisar("Lugar novo: %s!  +%d pontos" % [j.lugar.nome, Jogador.PREMIO_LUGAR * j.lugar.bonus], 4)
	if viagem >= 0.0:
		_viajar(dt)
	var achado := missoes.atualizar(dt, j.pos)
	if achado:
		sons.tocar("item", 0.8)
		var m: Dictionary = achado.missao
		var fim: bool = missoes.progresso(m) == m.itens.size()
		hud.avisar("Achou: %s!  %s" % [achado.item.nome, "Volte até %s." % m.dados.quem if fim else "(%d de %d)" % [missoes.progresso(m), m.itens.size()]], 4)

	_entregar_correio(dt)
	chefe.visao = clima.visao()
	var pegou := chefe.atualizar(dt, j)
	for e in chefe.eventos:
		_reagir(e)
	chefe.eventos.clear()
	if pegou:
		var no_pc := j.digitando
		j.digitando = false
		sons.tocar("grito")
		terminar("PEGO NO FLAGRA!", Textos.sortear(Textos.FLAGRAS if no_pc else Textos.BRONCAS))
	elif j.sono >= Jogador.SONO_MAXIMO:
		j.dormindo = true
		j.digitando = false
		terminar("APAGOU DE SONO!", Textos.sortear(Textos.DESMAIOS))
	elif fase == JOGANDO and missoes.tudo_feito() and correio.is_empty() and chefe.estado == Chefe.FORA:
		_zerar()

func _tecla(a: int, b: int) -> bool:
	return teclas.has(a) or teclas.has(b)

func _viajar(dt: float) -> void:
	var antes := viagem
	viagem += dt
	if antes < DURACAO_ELEVADOR / 2 and viagem >= DURACAO_ELEVADOR / 2:
		var torre := Mundo.torre_em(jogador.pos)
		jogador.pos = Mundo.elevador(torre, destino)
		jogador.direcao = PI / 2 * torre
		jogador.corpo = jogador.direcao
		jogador.inclinacao = -0.08
		sons.tocar("ding", 0.35)
	if viagem >= DURACAO_ELEVADOR:
		viagem = -1.0

func _reagir(e: String) -> void:
	match e:
		"radio":
			hud.avisar("Seu Jorge no rádio: \"Atenção, ele está subindo!\"", 4)
			sons.tocar("mensagem", 0.6)
		"chegou":
			sons.tocar("ding")
			hud.avisar("DING! O chefe saiu do elevador por aqui.")
		"viu":
			sons.tocar("grito")
			if jogador.digitando:
				_largar_computador()
				hud.avisar("\"O QUE VOCÊ ESTÁ FAZENDO NESSE COMPUTADOR?!\"", 3)
			else:
				hud.avisar("\"EI! VOCÊ ESTÁ DORMINDO?!\"", 3)
		"desistiu":
			hud.avisar("Ele perdeu você de vista.", 3)
		"saiu":
			hud.avisar("O chefe foi embora. Por enquanto.", 3)
		"furioso":
			sons.tocar("grito")
			hud.avisar("O chefe foi tirar satisfação: %s, %dº andar. Hora de dormir!" % [Predio.NOMES_TORRE[chefe.alvo.torre], chefe.alvo.andar + 1], 5)
		"briga":
			sons.tocar("grito")
			var z: Dictionary = Textos.ZOEIRAS[chefe.alvo.id]
			vitima.pos = chefe.pos + Vector3(-1.3 * signf(chefe.pos.x), 0, 0)
			vitima.direcao = atan2(-(chefe.pos.x - vitima.pos.x), 0)
			chefe.direcao = vitima.direcao + PI
			vitima.visible = chefe.alvo.id != "chefe"
			vitima.rotular(z.defesa, Color.WHITE, 2.1)
			boneco_chefe.rotular("VOCÊ ME PAGA!!!" if chefe.alvo.id != "chefe" else z.defesa, Color(1, 0.4, 0.3), 2.55)
		"fim_briga":
			vitima.hide()

func _andar_pedestres(dt: float) -> void:
	for d in pedestres:
		var p: Pessoa = d.p
		var a: Array = d.rota[d.n]
		var alvo := Vector3(a[0], a[1], 0.05)
		p.direcao = lerp_angle(p.direcao, atan2(-(alvo.x - p.pos.x), alvo.y - p.pos.y), minf(1.0, dt * 6))
		p.pos = p.pos.move_toward(alvo, d.vel * dt)
		if p.pos.distance_to(alvo) < 0.05:
			d.n = (d.n + 1) % d.rota.size()
		p.mostrar(p.passada(dt, d.vel))

# ---------- imagem e som ----------
func _desenhar(dt: float) -> void:
	var j := jogador
	var c := chefe
	var fugindo := c.estado == Chefe.PERSEGUE and fase != FIM
	if fase in [INICIO, CARREGANDO]:
		var a := tempo * 0.06 - 1.9
		_olhar_de(Vector3(cos(a) * 15, sin(a) * 15, 3.4), Vector3(0, 0, 4.5))
	else:
		_camera_do_jogador(dt)
	var olho := camera.position
	clima.atualizar(dt, olho, fase == JOGANDO)
	for e in clima.eventos:
		_reagir_clima(e)
	clima.eventos.clear()
	var olho_jogo := Vector3(olho.x, -olho.z, olho.y)
	predio.mostrar_perto(olho_jogo, 0 if clima.atual == 2 else 2)

	# seu boneco
	boneco.pos = j.pos
	boneco.direcao = j.corpo
	boneco.visible = fase not in [INICIO] and (not primeira_pessoa) and distancia > 0.75
	var linha := 14 + int(tempo * 1.2) % 2 if j.dormindo else (16 + int(tempo * 8) % 2 if j.digitando else boneco.passada(dt, j.velocidade, j.velocidade > 5))
	boneco.mostrar(linha)
	# o chefe
	boneco_chefe.visible = c.presente()
	boneco_chefe.pos = c.pos
	boneco_chefe.direcao = c.direcao
	var bravo := c.estado in [Chefe.PERSEGUE, Chefe.FURIOSO]
	if c.estado == Chefe.BRIGANDO or fase == FIM:
		boneco_chefe.mostrar(14 + int(tempo * 7) % 2)
	else:
		boneco_chefe.mostrar(boneco_chefe.passada(0.0 if fase == PAUSA else dt, c.velocidade, bravo))
		if boneco_chefe.placa:
			boneco_chefe.placa.text = "?" if c.desconfianca > 0.0 else ""
	if vitima.visible:
		vitima.mostrar(int(tempo * 6) % 2)

	for i in zzz.size():
		var s: Dictionary = predio.sonecas[i]
		var l := zzz[i]
		l.visible = fase != INICIO and not j.dormindo and absf(s.pos.z - j.pos.z) < 2.5 and s.pos.distance_to(j.pos) < 16
		if l.visible:
			l.position = Malha.g(s.pos + Vector3(0, 0, 1.75 + sin(tempo * 2.5) * 0.08))
			l.modulate = Color(0.5, 0.95, 0.55) if s.descoberto else Color(1, 0.82, 0.25)

	susto = move_toward(susto, 1.0 if fugindo else 0.0, dt * 2)
	efeito.set_shader_parameter("susto", susto * (0.75 + 0.25 * sin(tempo * 9)))
	_ambiente(dt, fugindo)
	hud.preto.color.a = 0.0 if viagem < 0.0 else minf(1.0, 1.6 * sin(PI * minf(1.0, viagem / DURACAO_ELEVADOR)))
	hud.local.text = _nome_do_local() + "\n" + clima.tipo().nome
	hud.pontos.text = "%d pontos\nrecorde %d" % [int(j.pontos), recorde]
	hud.missoes.text = missoes.resumo()
	hud.alerta.text = _alerta()
	hud.dica.text = _dica()
	hud.atualizar(dt, j, fase not in [INICIO, CARREGANDO, FIM, DIARIO])

func _olhar_de(p: Vector3, alvo: Vector3) -> void:
	camera.look_at_from_position(Malha.g(p), Malha.g(alvo))

func _camera_do_jogador(dt: float) -> void:
	var j := jogador
	var meta := (0.95 if j.dormindo else 1.55) + j.pos.z
	altura = meta if absf(meta - altura) > 1.5 else lerpf(altura, meta, minf(1.0, dt * 10))
	var frente := Vector3(-sin(j.direcao) * cos(j.inclinacao), cos(j.direcao) * cos(j.inclinacao), sin(j.inclinacao))
	var direita := Vector3(cos(j.direcao), sin(j.direcao), 0)
	var olho := Vector3(j.pos.x, j.pos.y, altura)
	if not primeira_pessoa:
		var ombro := direita * 0.5
		olho += ombro * maxf(0.0, mundo.raio(olho, olho + ombro * 1.4) * 1.4 - 0.4)
		var livre := maxf(0.05, mundo.raio(olho, olho - frente * 3.1) * 3.1 - 0.2)
		distancia = livre if livre < distancia else lerpf(distancia, livre, minf(1.0, dt * 5))
		olho -= frente * distancia
		olho.z = maxf(olho.z, 0.25)
	_olhar_de(olho, olho + frente)
	var peito := Malha.g(Vector3(j.pos.x, j.pos.y, altura - 0.2))
	RenderingServer.global_shader_parameter_set("g_lant_pos", peito)
	RenderingServer.global_shader_parameter_set("g_lant_dir", Malha.g(frente))

func _reagir_clima(e: String) -> void:
	match e:
		"mudou":
			hud.avisar("O tempo virou: %s. %s" % [clima.tipo().nome, clima.tipo().dica], 5)
		"trovao":
			sons.tocar("trovao", 0.7 if fase != PAUSA else 0.0)
		"apagao":
			hud.avisar("APAGÃO! No escuro, o chefe quase não enxerga.", 4)
		"luz_voltou":
			hud.avisar("A luz voltou.", 2)

func _ambiente(dt: float, fugindo: bool) -> void:
	var j := jogador
	var ativo := fase not in [PAUSA, FIM, CARREGANDO]
	var dentro := Mundo.torre_em(j.pos) != 0 and fase != INICIO
	var perto_agua := maxf(0.0, 1.0 - j.pos.distance_to(Vector3(0, 0, 1)) / 38)
	sons.continuo("agua", perto_agua * (0.2 if dentro else 0.55) if ativo else 0.0, dt)
	sons.continuo("chuva", (0.18 if dentro else 0.5) if ativo and clima.atual == 1 else 0.0, dt)
	sons.continuo("vento", (0.2 if dentro else 0.5) if ativo and clima.atual == 2 else 0.0, dt)
	sons.continuo("tensao", 0.3 if ativo and not fugindo and (clima.atual == 2 or clima.apagao > 0.0) else 0.0, dt)
	sons.continuo("perseguicao", 0.6 if ativo and fugindo else 0.0, dt)
	sons.continuo("ronco", 0.4 if ativo and j.dormindo and j.cochilo > 0.6 else 0.0, dt)
	if not ativo:
		return
	passo_j += j.velocidade * dt
	if passo_j > 2.0:
		passo_j = 0.0
		sons.tocar("passo", 0.18)
	passo_c += chefe.velocidade * dt
	if passo_c > 1.0:
		passo_c = 0.0
		if chefe.presente() and absf(chefe.pos.z - j.pos.z) < 3:
			sons.tocar("passo", 1.1 - chefe.pos.distance_to(j.pos) / 20)

func _nome_do_local() -> String:
	var p := jogador.pos
	var torre := Mundo.torre_em(p)
	if torre == 0:
		return "Rotatória" if Vector2(p.x, p.y).length() < 13 else ("Pracinha" if p.y > 18 and absf(p.x) < 8 else "Jardim")
	var n := Mundo.andar_em(p.z)
	return "%s, %dº andar\n%s" % [Predio.NOMES_TORRE[torre], n + 1, Predio.NOMES_ANDAR[torre][n]]

func _alerta() -> String:
	var c := chefe
	var j := jogador
	if fase not in [JOGANDO, DIGITANDO, COMPUTADOR] or not c.presente() or c.estado in [Chefe.FURIOSO, Chefe.BRIGANDO]:
		return ""
	if c.estado == Chefe.PERSEGUE:
		return "CORRE!!!"
	if c.desconfianca > 0.0:
		return "ACORDA!" if j.dormindo else "DISFARÇA!"
	var d := c.pos.distance_to(j.pos)
	if absf(c.pos.z - j.pos.z) > 2.5 or d > 22:
		return ""
	if clima.atual == 2 or clima.apagao > 0.0:
		return "Passos por perto..." if d < 12 else ""
	var a := rad_to_deg(wrapf(atan2(-(c.pos.x - j.pos.x), c.pos.y - j.pos.y) - j.direcao, -PI, PI))
	return "Chefe %s: %d m" % ["à frente" if absf(a) < 45 else ("atrás" if absf(a) > 135 else ("à esquerda" if a > 0 else "à direita")), int(d)]

func _dica() -> String:
	var j := jogador
	if fase != JOGANDO or viagem >= 0.0 or j.dormindo:
		return ""
	var m := missoes.pessoa_perto(j.pos)
	if m:
		return "E  falar com %s" % m.dados.quem
	var c := missoes.computador_perto(j.pos)
	if c:
		return "E  usar o computador: %s" % Textos.ZOEIRAS[c.id].dono
	if no_elevador():
		return "E  chamar o elevador"
	if j.lugar:
		return "Segure ESPAÇO: %s (bônus x%d)" % [j.lugar.nome, j.lugar.bonus]
	return ""
