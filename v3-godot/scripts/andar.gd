class_name Andar
extends RefCounted
## Desenha um andar em medidas da torre (u, v, altura) e registra as colisões.

var predio: Predio
var torre: int
var n: int
var z: float
var malha: Malha
var gente: Malha               ## pessoas sentadas (sprites)
var textos: Node3D

func _init(predio_: Predio, torre_: int, n_: int) -> void:
	predio = predio_
	torre = torre_
	n = n_
	z = Mundo.z_andar(n)
	gente = predio.nova_malha()

func p3(u: float, v: float, h: float) -> Vector3:
	return Vector3(torre * (Mundo.RECUO + u), v, z + h)

func caixa(u0: float, v0: float, h0: float, u1: float, v1: float, h1: float, cor: Color, solido := true, opaco := true, brilho := 0) -> void:
	malha.caixa(p3(u0, v0, h0), p3(u1, v1, h1), cor, brilho)
	if solido:
		predio.mundo.solido(p3(u0, v0, h0), p3(u1, v1, h1), opaco)

func bloqueio(u0: float, v0: float, h0: float, u1: float, v1: float, h1: float) -> void:
	predio.mundo.solido(p3(u0, v0, h0), p3(u1, v1, h1))

func cilindro(u: float, v: float, h0: float, h1: float, r0: float, r1: float, cor: Color, lados := 8) -> void:
	malha.cilindro(torre * (Mundo.RECUO + u), v, z + h0, z + h1, r0, r1, cor, lados)

func esfera(u: float, v: float, h: float, r: float, cor: Color, rz: float) -> void:
	malha.esfera(p3(u, v, h), Vector3(r, r, rz), cor)

func vidro(u0: float, v0: float, h0: float, u1: float, v1: float, h1: float) -> void:
	predio.vidros.caixa(p3(u0, v0, h0), p3(u1, v1, h1), Color.WHITE)
	predio.mundo.solido(p3(u0, v0, h0), p3(u1, v1, h1), false)

func peca(u: float, v: float, giro := 0) -> Peca:
	return Peca.new(self, u, v, giro)

func sentar(u: float, v: float, frente: Vector2, quem: int) -> void:
	var p := p3(u, v, 0)
	Pessoa.quadro(gente, p, atan2(-frente.x * torre, frente.y), quem % 7 * 2, predio.luz.em(p + Vector3(0, 0, 1), Vector3.ZERO))

func soneca(nome: String, u: float, v: float, bonus: int) -> void:
	predio.sonecas.append({"nome": nome, "pos": p3(u, v, 0), "bonus": bonus, "descoberto": false})

## Um computador que dá para usar escondido. O dono foi tomar café...
func computador(id: String, u: float, v: float, giro: int) -> void:
	var p := peca(u, v, giro)
	Moveis.estacao(p, 1, false, Cor.c(200, 90, 80))
	var q := p.ponto(0, -0.8)
	predio.computadores[id] = {"pos": p3(q.x, q.y, 0), "torre": torre, "andar": n}

func texto(t: String, u: float, v: float, h: float, tamanho: float, cor := Color.WHITE, olhando := "fundo") -> void:
	var graus: float = {"fundo": -90.0 * torre, "jardim": 90.0 * torre, "norte": 0.0, "sul": 180.0}[olhando]
	Predio.placa(textos, t, p3(u, v, h), graus, tamanho, cor)
