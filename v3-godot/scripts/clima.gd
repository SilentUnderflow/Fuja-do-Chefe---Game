class_name Clima
extends Node3D
## Os três climas. Cada um muda a luz, a neblina, os sons e as regras.

const DURACAO := 150.0
const TIPOS := [
	{"nome": "Fim de tarde", "dica": "Calorzinho: o sono aumenta mais rápido.",
		"ceu": Vector3(1.0, 0.80, 0.62), "neblina": Vector3(0.80, 0.50, 0.38), "topo": Vector3(0.28, 0.28, 0.52), "nuvem": Vector3(0.95, 0.60, 0.48),
		"lampada": Vector3(1.0, 0.92, 0.74), "dentro": Vector3(0.12, 0.09, 0.09), "fora_d": 0.0105, "dentro_d": 0.02,
		"lanterna": 0.0, "chuva": 0.0, "limpo": 1.0, "visao": 17.0, "cansaco": 1.35, "pontos": 1.0},
	{"nome": "Tempestade", "dica": "Vai faltar luz! E na chuva não dá para dormir no jardim.",
		"ceu": Vector3(0.34, 0.40, 0.52), "neblina": Vector3(0.15, 0.18, 0.24), "topo": Vector3(0.07, 0.08, 0.12), "nuvem": Vector3(0.20, 0.23, 0.29),
		"lampada": Vector3(0.86, 0.88, 0.82), "dentro": Vector3(0.03, 0.04, 0.06), "fora_d": 0.027, "dentro_d": 0.035,
		"lanterna": 0.9, "chuva": 1.0, "limpo": 0.0, "visao": 12.0, "cansaco": 1.0, "pontos": 1.25},
	{"nome": "Névoa", "dica": "Ninguém enxerga direito, nem o chefe. Escute os passos.",
		"ceu": Vector3(0.60, 0.63, 0.62), "neblina": Vector3(0.53, 0.56, 0.55), "topo": Vector3(0.46, 0.49, 0.49), "nuvem": Vector3(0.56, 0.58, 0.57),
		"lampada": Vector3(0.66, 0.78, 0.56), "dentro": Vector3(0.15, 0.18, 0.16), "fora_d": 0.085, "dentro_d": 0.075,
		"lanterna": 0.75, "chuva": 0.0, "limpo": 0.0, "visao": 9.0, "cansaco": 1.1, "pontos": 1.5},
]

var atual := 0
var restante := DURACAO
var valores := {}
var energia := 1.0             ## 0 durante o apagão
var apagao := 0.0
var proximo_apagao := 14.0
var raio := 0.0
var proximo_raio := 4.0
var trovao := -1.0
var piscar := 0.0
var eventos: Array[String] = []
var ceu: MeshInstance3D
var chuva: MeshInstance3D
var mat_ceu := ShaderMaterial.new()

func _init() -> void:
	mat_ceu.shader = load("res://shaders/ceu.gdshader")
	var esfera := SphereMesh.new()
	esfera.radius = 190.0
	esfera.height = 380.0
	esfera.radial_segments = 24
	esfera.rings = 12
	ceu = MeshInstance3D.new()
	ceu.mesh = esfera
	ceu.material_override = mat_ceu
	mat_ceu.render_priority = -100
	add_child(ceu)
	var m := Malha.new()
	for i in 420:
		var k := m.v.size()
		var s := Vector3(randf(), randf(), randf())
		for t in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
			m.v.append(Vector3.ZERO)
			m.uv.append(t)
			m.uv2.append(Vector2(s.x, s.y))
			m.cores.append(Color(s.z, 0, 0))
		m.idx.append_array(PackedInt32Array([k, k + 1, k + 2, k, k + 2, k + 3]))
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/chuva.gdshader")
	chuva = m.criar_no(self, mat, "chuva")
	chuva.custom_aabb = AABB(Vector3.ONE * -500, Vector3.ONE * 1000)

func tipo() -> Dictionary:
	return TIPOS[atual]

func mudar(novo: int, na_hora := false) -> void:
	atual = novo
	restante = DURACAO
	apagao = 0.0
	proximo_apagao = randf_range(12, 22)
	proximo_raio = randf_range(2, 5)
	if na_hora:
		valores = tipo().duplicate()

func visao() -> float:
	return 6.0 if apagao > 0.0 else tipo().visao

func atualizar(dt: float, camera: Vector3, contar: bool) -> void:
	if contar:
		restante -= dt
		if restante <= 0.0:
			mudar((atual + randi_range(1, 2)) % 3)
			eventos.append("mudou")
	var alvo := tipo()
	for chave: String in alvo:
		if alvo[chave] is Vector3 or alvo[chave] is float:
			valores[chave] = lerp(valores[chave], alvo[chave], minf(1.0, dt * 0.6))
	if atual == 1:
		_tempestade(dt, contar)
	piscar -= dt
	if piscar < -randf_range(2.0, 14.0):          # lâmpada velha dando mau contato
		piscar = 0.12
	var meta := 0.0 if apagao > 0.0 else (0.72 if piscar > 0.0 and atual > 0 else 1.0)
	energia = move_toward(energia, meta, dt * 9.0)
	raio = maxf(0.0, raio - dt * 3.2)
	_enviar()
	ceu.position = camera
	chuva.visible = valores.chuva > 0.03

func _tempestade(dt: float, contar: bool) -> void:
	proximo_raio -= dt
	if proximo_raio <= 0.0:
		proximo_raio = randf_range(5, 13)
		raio = randf_range(0.6, 1.0)
		trovao = randf_range(0.3, 1.4)
	if trovao >= 0.0:
		trovao -= dt
		if trovao < 0.0:
			eventos.append("trovao")
	if apagao > 0.0:
		apagao -= dt
		if apagao <= 0.0:
			eventos.append("luz_voltou")
	elif contar:
		proximo_apagao -= dt
		if proximo_apagao <= 0.0:
			proximo_apagao = randf_range(20, 36)
			apagao = randf_range(6, 10)
			eventos.append("apagao")

func _enviar() -> void:
	var v := valores
	var g := {"g_ceu": v.ceu, "g_lampada": v.lampada, "g_neblina": v.neblina, "g_neblina_dentro": v.dentro * (0.35 + 0.65 * energia),
		"g_densidade": Vector2(v.fora_d, v.dentro_d), "g_lanterna": maxf(v.lanterna, 1.5 if apagao > 0.0 else 0.0),
		"g_raio": raio, "g_energia": energia, "g_chuva": v.chuva}
	for nome: String in g:
		RenderingServer.global_shader_parameter_set(nome, g[nome])
	mat_ceu.set_shader_parameter("topo", v.topo)
	mat_ceu.set_shader_parameter("nuvem", v.nuvem)
	mat_ceu.set_shader_parameter("limpo", v.limpo)
