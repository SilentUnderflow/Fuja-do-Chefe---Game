class_name Chefe
extends RefCounted
## O chefe: chega de elevador, patrulha, persegue quem dorme e corre para
## brigar com o dono do computador quando recebe uma zoeira.

enum {FORA, PATRULHA, PERSEGUE, PROCURA, SAINDO, FURIOSO, BRIGANDO}

const DIFICULDADE_MAXIMA_EM := 300.0
const PERCEBER := 0.45                 ## perdão para quem acorda no susto
const DESISTIR := 5.0                  ## sem ver você durante a perseguição
const PEGAR := 1.0
const AVISO_RADIO := 6.0
const TEMPO_BRIGA := 9.0

var mundo: Mundo
var estado := FORA
var pos := Vector3(0, 0, -50)
var direcao := 0.0
var velocidade := 0.0
var tempo := 0.0
var espera := 14.0
var caminho: Array[Vector3] = []
var recalcular := 0.0
var paradas := 0
var parado := 0.0
var desconfianca := 0.0
var sem_ver := 0.0
var vendo := false
var olhar := 0.0
var avisou := false
var alvo := {}                         ## computador da briga
var visao := 17.0
var eventos: Array[String] = []

func _init(m: Mundo) -> void:
	mundo = m

func dificuldade() -> float:
	return minf(1.0, tempo / DIFICULDADE_MAXIMA_EM)

func presente() -> bool:
	return estado != FORA

func enfurecer(computador: Dictionary) -> void:
	alvo = computador
	if estado == FORA:
		pos = Mundo.elevador(alvo.torre, alvo.andar)
	_mudar(FURIOSO)
	caminho = mundo.caminho(pos, alvo.pos)
	eventos.append("furioso")

func ve(j: Jogador) -> bool:
	var d := Vector2(j.pos.x - pos.x, j.pos.y - pos.y)
	var dist := d.length()
	if dist > visao or absf(j.pos.z - pos.z) > 2.2:
		return false
	if dist > 2.0 and Vector2(-sin(direcao), cos(direcao)).dot(d) / dist < 0.3:
		return false
	return mundo.enxerga(pos + Vector3(0, 0, 1.6), j.pos + Vector3(0, 0, 0.9 if j.dormindo else 1.4))

## Devolve true se pegou o jogador.
func atualizar(dt: float, j: Jogador) -> bool:
	tempo += dt
	velocidade = 0.0
	if estado == FORA:
		espera -= dt * (1.7 if j.dormindo else 1.0)       # dormir atrai o chefe
		if espera <= AVISO_RADIO and not avisou and j.efeitos.has("radio"):
			avisou = true
			eventos.append("radio")
		if espera <= 0.0:
			_chegar(j)
		return false
	if estado == FURIOSO:
		_andar(dt, 4.6)
		if caminho.is_empty():
			_mudar(BRIGANDO)
			parado = TEMPO_BRIGA
			eventos.append("briga")
		return false
	if estado == BRIGANDO:
		parado -= dt
		if parado <= 0.0:
			alvo = {}
			_ir_embora()
			eventos.append("fim_briga")
		return false

	olhar -= dt
	if olhar <= 0.0:                      # olhar custa caro; 12 vezes por segundo basta
		olhar = 0.08
		vendo = ve(j)
	if estado == PERSEGUE:
		return _perseguir(dt, j)
	if vendo and j.suspeito():
		desconfianca += dt
		_virar(j.pos, dt)
		if desconfianca > PERCEBER * (2.2 if j.efeitos.has("silencio") else 1.0):
			_mudar(PERSEGUE)
			sem_ver = 0.0
			eventos.append("viu")
		return false
	desconfianca = maxf(0.0, desconfianca - dt)
	_patrulhar(dt, j)
	return false

func _mudar(novo: int) -> void:
	estado = novo
	caminho = []
	recalcular = 0.0
	parado = 0.0
	desconfianca = 0.0

func _torre() -> int:
	var t := Mundo.torre_em(pos)
	return t if t else (Mundo.TORRE_A if pos.x < 0 else Mundo.TORRE_B)

func _chegar(j: Jogador) -> void:
	var torre := Mundo.torre_em(j.pos)
	var andar := Mundo.andar_em(j.pos.z) if torre else 0
	if torre == 0:
		torre = Mundo.TORRE_A if j.pos.x < 0 else Mundo.TORRE_B
	pos = Mundo.elevador(torre, andar)
	direcao = PI / 2 * torre
	paradas = randi_range(3, 5)
	_mudar(PATRULHA)
	parado = 1.2                          # respira na porta, dando tempo de acordar
	eventos.append("chegou")

## Metade das paradas é perto de você; o resto é pelo andar.
func _sortear_parada(j: Jogador) -> Vector3:
	var n := Mundo.nivel(pos)
	if Mundo.nivel(j.pos) == n and randf() < 0.5:
		return Vector3(j.pos.x + randf_range(-4, 4), j.pos.y + randf_range(-4, 4), pos.z)
	if n == Vector2i.ZERO and Mundo.torre_em(j.pos) == 0:
		return Vector3(randf_range(-18, 18), randf_range(-26, 28), pos.z)
	return Mundo.ponto(_torre(), randf_range(1, 18), randf_range(-12, 12), pos.z)

func _ir_embora() -> void:
	_mudar(SAINDO)
	caminho = mundo.caminho(pos, Mundo.elevador(_torre(), Mundo.nivel(pos).y))

func _patrulhar(dt: float, j: Jogador) -> void:
	if parado > 0.0:
		parado -= dt
		direcao += sin(tempo * 2.2) * dt
	elif not caminho.is_empty():
		_andar(dt, lerpf(1.9, 2.7, dificuldade()) * (0.88 if j.efeitos.has("cafe") else 1.0))
		if caminho.is_empty() and estado != SAINDO:
			parado = randf_range(0.6, 1.6)
	elif estado == SAINDO:
		estado = FORA
		pos.z = -50
		avisou = false
		espera = randf_range(lerpf(14, 7, dificuldade()), lerpf(26, 14, dificuldade()))
		eventos.append("saiu")
	else:
		paradas -= 1
		if paradas < 0:
			_ir_embora()
		else:
			caminho = mundo.caminho(pos, _sortear_parada(j))

func _perseguir(dt: float, j: Jogador) -> bool:
	if pos.distance_to(j.pos) < PEGAR:
		return true
	sem_ver = 0.0 if vendo else sem_ver + dt
	if sem_ver > DESISTIR:
		_mudar(PROCURA)
		paradas = 2
		parado = 1.5
		eventos.append("desistiu")
		return false
	recalcular -= dt
	if recalcular <= 0.0:
		recalcular = 0.45
		caminho = mundo.caminho(pos, j.pos)
	if vendo and pos.distance_to(j.pos) < 2.2 and absf(j.pos.z - pos.z) < 0.6:
		caminho = [j.pos]                 # bote final
	_andar(dt, lerpf(4.4, 6.0, dificuldade()) * (0.88 if j.efeitos.has("cafe") else 1.0))
	return false

func _virar(p: Vector3, dt: float) -> void:
	direcao = lerp_angle(direcao, atan2(-(p.x - pos.x), p.y - pos.y), minf(1.0, dt * 9))

func _andar(dt: float, vel: float) -> void:
	velocidade = vel if not caminho.is_empty() else 0.0
	var resta := vel * dt
	while resta > 0.0 and not caminho.is_empty():
		var d := pos.distance_to(caminho[0])
		if d > 0.05:
			_virar(caminho[0], dt)
		if d <= resta:
			pos = caminho.pop_front()
			resta -= d
		else:
			pos = pos.move_toward(caminho[0], resta)
			resta = 0.0
