class_name Hud
extends Control
## Tudo que aparece escrito na tela.

const AMARELO := Color(1, 0.84, 0.36)
const CREME := Color(0.95, 0.92, 0.84)

var local: Label
var pontos: Label
var missoes: Label
var alerta: Label
var aviso: Label
var dica: Label
var barra: ColorRect
var fundo_barra: ColorRect
var rotulo_sono: Label
var painel: PanelContainer
var titulo: Label
var texto: Label
var rodape: Label
var celular: PanelContainer
var conversa: Label
var preto: ColorRect
var tempo_aviso := 0.0
var tempo_celular := 0.0
var jogo_visivel: Array[Control] = []

func _init() -> void:
	set_anchors_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE

func _rotulo(tam: int, cor: Color, preset: int, r: Rect2, alinhar := HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var l := Label.new()
	_estilo(l, tam, cor)
	l.horizontal_alignment = alinhar
	l.set_anchors_preset(preset)
	l.offset_left = r.position.x
	l.offset_top = r.position.y
	l.offset_right = r.end.x
	l.offset_bottom = r.end.y
	add_child(l)
	jogo_visivel.append(l)
	return l

func _estilo(l: Label, tam: int, cor: Color) -> void:
	l.add_theme_font_override("font", Predio.fonte)
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_color_override("font_color", cor)
	l.add_theme_color_override("font_outline_color", Color(0.06, 0.04, 0.08))
	l.add_theme_constant_override("outline_size", 8)

func _caixa(cor: Color, borda: Color) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = cor
	s.border_color = borda
	s.set_border_width_all(4)
	s.set_content_margin_all(22)
	return s

func _ready() -> void:
	var D := HORIZONTAL_ALIGNMENT_RIGHT
	var C := HORIZONTAL_ALIGNMENT_CENTER
	local = _rotulo(28, CREME, PRESET_TOP_LEFT, Rect2(24, 14, 500, 90))
	pontos = _rotulo(32, AMARELO, PRESET_TOP_RIGHT, Rect2(-444, 12, 420, 70), D)
	missoes = _rotulo(24, CREME, PRESET_TOP_RIGHT, Rect2(-524, 104, 500, 260), D)
	alerta = _rotulo(52, Color(1, 0.35, 0.28), PRESET_CENTER_TOP, Rect2(-400, 84, 800, 60), C)
	aviso = _rotulo(34, AMARELO, PRESET_CENTER_TOP, Rect2(-330, 150, 660, 110), C)
	aviso.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	dica = _rotulo(32, CREME, PRESET_CENTER_BOTTOM, Rect2(-560, -130, 1120, 40), C)
	rotulo_sono = _rotulo(26, CREME, PRESET_BOTTOM_LEFT, Rect2(24, -82, 400, 30))
	fundo_barra = ColorRect.new()
	fundo_barra.color = Color(0.06, 0.04, 0.08, 0.85)
	fundo_barra.set_anchors_preset(PRESET_BOTTOM_LEFT)
	fundo_barra.position = Vector2(24, -46)
	fundo_barra.size = Vector2(308, 24)
	add_child(fundo_barra)
	jogo_visivel.append(fundo_barra)
	barra = ColorRect.new()
	barra.position = Vector2(4, 4)
	fundo_barra.add_child(barra)

	preto = ColorRect.new()
	preto.color = Color(0.02, 0.02, 0.04, 0)
	preto.set_anchors_preset(PRESET_FULL_RECT)
	preto.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(preto)

	celular = PanelContainer.new()
	celular.add_theme_stylebox_override("panel", _caixa(Color(0.08, 0.13, 0.12, 0.95), Color(0.35, 0.8, 0.55)))
	celular.set_anchors_preset(PRESET_BOTTOM_RIGHT)
	celular.grow_horizontal = GROW_DIRECTION_BEGIN
	celular.grow_vertical = GROW_DIRECTION_BEGIN
	celular.offset_right = -24
	celular.offset_bottom = -24
	add_child(celular)
	conversa = Label.new()
	_estilo(conversa, 26, Color(0.8, 1, 0.86))
	conversa.custom_minimum_size.x = 400
	conversa.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	celular.add_child(conversa)
	celular.hide()

	var centro := CenterContainer.new()
	centro.set_anchors_preset(PRESET_FULL_RECT)
	centro.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(centro)
	painel = PanelContainer.new()
	painel.add_theme_stylebox_override("panel", _caixa(Color(0.07, 0.06, 0.10, 0.92), AMARELO))
	centro.add_child(painel)
	var pilha := VBoxContainer.new()
	pilha.add_theme_constant_override("separation", 14)
	painel.add_child(pilha)
	titulo = Label.new()
	texto = Label.new()
	rodape = Label.new()
	_estilo(titulo, 64, AMARELO)
	_estilo(texto, 28, CREME)
	_estilo(rodape, 28, Color(0.5, 0.95, 0.65))
	for l: Label in [titulo, texto, rodape]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		pilha.add_child(l)
	texto.custom_minimum_size.x = 900
	texto.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	painel.hide()

func mostrar_painel(t: String, corpo: String, pe: String, esquerda := false) -> void:
	titulo.text = t
	texto.text = corpo
	rodape.text = pe
	texto.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT if esquerda else HORIZONTAL_ALIGNMENT_CENTER
	painel.show()
	painel.reset_size()

func avisar(t: String, segundos := 3.5) -> void:
	aviso.text = t
	tempo_aviso = segundos

func celular_mostrar(t: String, segundos := 6.0) -> void:
	conversa.text = t
	tempo_celular = segundos
	celular.show()
	celular.reset_size()

func atualizar(dt: float, j: Jogador, em_jogo: bool) -> void:
	for c in jogo_visivel:
		c.visible = em_jogo
	tempo_aviso -= dt
	if tempo_aviso <= 0.0:
		aviso.text = ""
	tempo_celular -= dt
	if tempo_celular <= 0.0:
		celular.hide()
	var f := j.sono / Jogador.SONO_MAXIMO
	barra.size = Vector2(300 * f, 16)
	barra.color = Color(0.45, 0.75, 0.95).lerp(Color(0.95, 0.25, 0.2), f)
	rotulo_sono.text = "SONO" + ("  Zzz... x%d" % j.multiplicador() if j.dormindo else ("  VOCÊ VAI DESMAIAR!" if f > 0.8 else ""))
