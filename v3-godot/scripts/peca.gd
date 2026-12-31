class_name Peca
extends RefCounted
## Um lugar no andar com direção: giro em voltas de 90 graus.
## a = direita do móvel, b = frente, h = altura.

var andar                      ## Andar ou Jardim
var u: float
var v: float
var c: int
var s: int

func _init(andar_, u_: float, v_: float, giro := 0) -> void:
	andar = andar_
	u = u_
	v = v_
	c = [1, 0, -1, 0][giro % 4]
	s = [0, 1, 0, -1][giro % 4]

func ponto(a: float, b: float) -> Vector2:
	return Vector2(u + a * c - b * s, v + a * s + b * c)

func caixa(a0: float, b0: float, h0: float, a1: float, b1: float, h1: float, cor: Color, brilho := 0) -> void:
	var p := ponto(a0, b0)
	var q := ponto(a1, b1)
	andar.caixa(p.x, p.y, h0, q.x, q.y, h1, cor, false, true, brilho)

func cilindro(a: float, b: float, h0: float, h1: float, r0: float, r1: float, cor: Color, lados := 7) -> void:
	var p := ponto(a, b)
	andar.cilindro(p.x, p.y, h0, h1, r0, r1, cor, lados)

func esfera(a: float, b: float, h: float, r: float, cor: Color, rz := 0.0) -> void:
	var p := ponto(a, b)
	andar.esfera(p.x, p.y, h, r, cor, rz if rz > 0.0 else r)

func bloqueio(a0: float, b0: float, a1: float, b1: float, h1: float) -> void:
	var p := ponto(a0, b0)
	var q := ponto(a1, b1)
	andar.bloqueio(p.x, p.y, 0.0, q.x, q.y, h1)

## Uma pessoa sentada em (a, b), virada para a frente do móvel.
func sentar(a: float, b: float, n: int) -> void:
	var p := ponto(a, b)
	andar.sentar(p.x, p.y, Vector2(-s, c), n)
