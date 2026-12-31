class_name Pessoa
extends Node3D
## Personagem em pixel art dentro do mundo 3D. O sprite sempre olha para a
## câmera, e o shader escolhe frente, lado ou costas conforme o ângulo.

static var shader: Shader = load("res://shaders/pessoa.gdshader")

var material := ShaderMaterial.new()
var pos := Vector3.ZERO        ## nas medidas do jogo (z para cima)
var direcao := 0.0             ## em radianos
var fase := 0.0
var corpo: MeshInstance3D
var placa: Label3D
var luz: Luz

## Acrescenta um quadradinho de sprite a uma malha.
static func quadro(m: Malha, p: Vector3, dir_: float, linha: int, l: Vector2) -> void:
	var k := m.v.size()
	for t in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
		m.v.append(Malha.g(p))
		m.uv.append(t)
		m.uv2.append(Vector2(dir_, linha))
		m.cores.append(Color(l.x, l.y, 0))
	m.idx.append_array(PackedInt32Array([k, k + 1, k + 2, k, k + 2, k + 3]))

static func criar(pai: Node, folha: String, linhas: int, luz_: Luz) -> Pessoa:
	var p := Pessoa.new()
	p.luz = luz_
	p.material.shader = shader
	p.material.set_shader_parameter("folha", load("res://arte/%s.png" % folha))
	p.material.set_shader_parameter("linhas", linhas)
	p.material.set_shader_parameter("linha", 0)
	var m := Malha.new()
	quadro(m, Vector3.ZERO, 0, 0, Vector2.ONE)
	p.corpo = m.criar_no(p, p.material)
	p.corpo.extra_cull_margin = 2.0
	pai.add_child(p)
	return p

func rotular(texto: String, cor: Color, altura := 2.05) -> void:
	if placa == null:
		placa = Label3D.new()
		placa.font = Predio.fonte
		placa.font_size = 48
		placa.outline_size = 14
		placa.outline_modulate = Color(0.08, 0.05, 0.1)
		placa.pixel_size = 0.009
		placa.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		placa.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		placa.visibility_range_end = 22.0
		add_child(placa)
	placa.position.y = altura
	placa.text = texto
	placa.modulate = cor

func mostrar(linha: int) -> void:
	position = Malha.g(pos)
	material.set_shader_parameter("linha", linha)
	material.set_shader_parameter("direcao", direcao)
	material.set_shader_parameter("luz", luz.em(pos + Vector3(0, 0, 1), Vector3.ZERO))

## Linha da folha para andar (2 a 7) ou correr (8 a 13).
func passada(dt: float, velocidade: float, correndo := false) -> int:
	if velocidade < 0.1:
		fase += dt
		return int(fase * 1.6) % 2
	fase = fposmod(fase + dt * velocidade * (0.42 if correndo else 0.55), 1.0)
	return (8 if correndo else 2) + int(fase * 6) % 6
