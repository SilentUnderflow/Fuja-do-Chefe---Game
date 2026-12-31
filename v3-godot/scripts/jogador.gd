class_name Jogador
extends RefCounted
## O funcionário: andar, correr, dormir, pontos e barra de sono.

const VEL_ANDAR := 3.8
const VEL_CORRER := 6.4
const SONO_MAXIMO := 100.0
const RECUPERA := 9.0
const PONTOS_POR_SEGUNDO := 10.0
const PREMIO_LUGAR := 100
const ALCANCE_SONECA := 1.6

var pos: Vector3
var direcao := 0.0             ## para onde a câmera olha, em radianos
var inclinacao := -0.08
var corpo := 0.0               ## para onde o boneco está virado
var queda := 0.0
var sono := 35.0
var pontos := 0.0
var dormindo := false
var digitando := false
var cochilo := 0.0
var velocidade := 0.0
var lugar := {}                ## lugar de soneca ao alcance, se houver
var efeitos := {}

func _init(p: Vector3) -> void:
	pos = p

func suspeito() -> bool:
	return dormindo or digitando

func multiplicador() -> int:
	return mini(5, 1 + int(cochilo / 1.5))

func achar_lugar(sonecas: Array[Dictionary]) -> void:
	lugar = {}
	var melhor := ALCANCE_SONECA
	for s in sonecas:
		var d := pos.distance_to(s.pos)
		if d < melhor:
			melhor = d
			lugar = s

## Devolve true se acabou de descobrir o lugar.
func atualizar(dt: float, mundo: Mundo, comando: Vector2, correr: bool, quer_dormir: bool, dificuldade: float, clima: Clima) -> bool:
	dormindo = quer_dormir
	velocidade = 0.0
	if not dormindo and comando != Vector2.ZERO:
		velocidade = (VEL_CORRER if correr else VEL_ANDAR) * (0.85 if sono > 75 else 1.0)
		var d := comando.normalized().rotated(direcao)
		pos = mundo.mover(pos, d * velocidade * dt)
		corpo = lerp_angle(corpo, atan2(-d.x, d.y), minf(1.0, dt * 14))
	var chao := mundo.chao(pos)
	if pos.z > chao + 0.02:
		queda = minf(20.0, queda + 14 * dt)
		pos.z = maxf(chao, pos.z - maxf(queda, 1.5) * dt)
	else:
		pos.z = chao
		queda = 0.0

	if not dormindo:
		cochilo = 0.0
		var cansaco := (0.8 + 0.7 * dificuldade) * (1.9 if velocidade > 5 else 1.0) * float(clima.tipo().cansaco)
		sono = minf(SONO_MAXIMO, sono + cansaco * dt)
		return false
	cochilo += dt
	sono = maxf(0.0, sono - RECUPERA * dt * (1.5 if efeitos.has("soneca") else 1.0))
	var bonus: float = lugar.get("bonus", 1)
	pontos += PONTOS_POR_SEGUNDO * multiplicador() * bonus * dt * float(clima.tipo().pontos) * (1.5 if efeitos.has("cinema") else 1.0)
	if lugar and not lugar.descoberto and cochilo > 1.0:
		lugar.descoberto = true
		pontos += PREMIO_LUGAR * bonus
		return true
	return false
