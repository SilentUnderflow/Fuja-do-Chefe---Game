class_name Mundo
extends RefCounted
## Regras físicas: medidas, colisão, linha de visão e caminhos.

const ANDARES := 7
const PE_DIREITO := 3.6
const Z_TERREO := 0.05
const RECUO := 20.0            ## distância do centro da rotatória até cada torre
const LARGURA := 24.0          ## u: da fachada do jardim até o fundo
const FRENTE := 14.0           ## v: de -14 a 14
const LIMITE := Vector2(51, 33)
const TORRE_A := -1
const TORRE_B := 1
const POCO := [20.5, 5.0, 23.7, 9.2]   ## buraco da escada: u0, v0, u1, v1

const DEGRAU := 0.35
const RAIO_CORPO := 0.3
const ALTURA_CORPO := 1.7

var solidos: Array[Caixa] = []
var celulas := {}              ## Vector3i -> Array de Caixa
var grades := {}
var escadas := {}

class Caixa:
	var a: Vector3
	var b: Vector3
	var aabb: AABB
	var opaco := true

func _init() -> void:
	escadas[TORRE_A] = Escada.new(TORRE_A)
	escadas[TORRE_B] = Escada.new(TORRE_B)

static func z_andar(andar: int) -> float:
	return Z_TERREO + andar * PE_DIREITO

static func ponto(torre: int, u: float, v: float, z := 0.0) -> Vector3:
	return Vector3(torre * (RECUO + u), v, z)

static func elevador(torre: int, andar: int) -> Vector3:
	return ponto(torre, 21.0, 1.2, z_andar(andar))

## Torre naquele ponto, ou 0 se for o jardim.
static func torre_em(p: Vector3) -> int:
	if absf(p.x) >= RECUO and absf(p.x) <= RECUO + LARGURA and absf(p.y) <= FRENTE:
		return TORRE_A if p.x < 0 else TORRE_B
	return 0

static func andar_em(z: float) -> int:
	return clampi(int((z + 0.4) / PE_DIREITO), 0, ANDARES - 1)

static func no_poco(p: Vector3) -> bool:
	var u := absf(p.x) - RECUO
	return u >= POCO[0] and u <= POCO[2] and p.y >= POCO[1] and p.y <= POCO[3]

## O térreo e o jardim formam um nível só; cada andar alto é outro.
static func nivel(p: Vector3) -> Vector2i:
	var torre := torre_em(p)
	var andar := andar_em(p.z)
	return Vector2i.ZERO if torre == 0 or andar == 0 else Vector2i(torre, andar)

# ---------- colisão ----------
func _cel(p: Vector3) -> Vector3i:
	return Vector3i(floori(p.x * 0.5), floori(p.y * 0.5), floori(p.z / 1.8))

func solido(p0: Vector3, p1: Vector3, opaco := true) -> void:
	var c := Caixa.new()
	c.a = p0.min(p1)
	c.b = p0.max(p1)
	c.aabb = AABB(c.a, c.b - c.a)
	c.opaco = opaco
	solidos.append(c)
	var i0 := _cel(c.a)
	var i1 := _cel(c.b)
	for i in range(i0.x, i1.x + 1):
		for j in range(i0.y, i1.y + 1):
			for k in range(i0.z, i1.z + 1):
				var chave := Vector3i(i, j, k)
				if not celulas.has(chave):
					celulas[chave] = []
				celulas[chave].append(c)

func solido_redondo(cx: float, cy: float, raio: float, z0: float, z1: float, fatias := 9) -> void:
	var passo := 2 * raio / fatias
	for i in fatias:
		var y := -raio + passo * i
		var meio := sqrt(maxf(0.0, raio * raio - pow(y + passo / 2, 2)))
		solido(Vector3(cx - meio, cy + y, z0), Vector3(cx + meio, cy + y + passo, z1))

func _perto(p0: Vector3, p1: Vector3) -> Array:
	var r := []
	var i0 := _cel(p0)
	var i1 := _cel(p1)
	for i in range(i0.x, i1.x + 1):
		for j in range(i0.y, i1.y + 1):
			for k in range(i0.z, i1.z + 1):
				for c: Caixa in celulas.get(Vector3i(i, j, k), []):
					if c.a.x < p1.x and c.b.x > p0.x and c.a.y < p1.y and c.b.y > p0.y:
						r.append(c)
	return r

func bloqueado(p: Vector3) -> bool:
	if absf(p.x) > LIMITE.x - 0.5 or absf(p.y) > LIMITE.y - 0.5:
		return true
	var baixo := p.z + DEGRAU
	var alto := p.z + ALTURA_CORPO
	for c: Caixa in _perto(Vector3(p.x - RAIO_CORPO, p.y - RAIO_CORPO, baixo), Vector3(p.x + RAIO_CORPO, p.y + RAIO_CORPO, alto)):
		if c.b.z > baixo and c.a.z < alto:
			return true
	return false

func chao(p: Vector3) -> float:
	var melhor := 0.0
	var fundo := Vector3(p.x - 0.2, p.y - 0.2, maxf(-0.1, p.z - 4.0))
	for c: Caixa in _perto(fundo, Vector3(p.x + 0.2, p.y + 0.2, p.z + DEGRAU)):
		if c.b.z <= p.z + DEGRAU and c.b.z > melhor:
			melhor = c.b.z
	return melhor

## Anda em pedaços pequenos e desliza ao encostar na parede.
func mover(p: Vector3, d: Vector2) -> Vector3:
	var partes := maxi(1, ceili(maxf(absf(d.x), absf(d.y)) / 0.12))
	d /= partes
	for i in partes:
		if not bloqueado(Vector3(p.x + d.x, p.y, p.z)):
			p.x += d.x
		if not bloqueado(Vector3(p.x, p.y + d.y, p.z)):
			p.y += d.y
		p.z = maxf(p.z, chao(p))
	return p

## Fração do caminho de a até b livre de obstáculos (1 = tudo livre).
func raio(a: Vector3, b: Vector3, so_opacos := false) -> float:
	var total := a.distance_to(b)
	var partes := maxi(1, ceili(total / 1.5))
	var melhor := 1.0
	for i in partes:
		var p := a.lerp(b, float(i) / partes)
		var q := a.lerp(b, float(i + 1) / partes)
		for c: Caixa in _perto(p.min(q) - Vector3.ONE * 0.01, p.max(q) + Vector3.ONE * 0.01):
			if so_opacos and not c.opaco:
				continue
			var x: Variant = c.aabb.intersects_segment(a, b)
			if x != null:
				melhor = minf(melhor, a.distance_to(x) / total)
		if melhor < 1.0:
			return melhor
	return 1.0

func enxerga(a: Vector3, b: Vector3) -> bool:
	return raio(a, b, true) >= 0.999

# ---------- caminhos do chefe ----------
func grade(n: Vector2i) -> Grade:
	if not grades.has(n):
		grades[n] = Grade.new(self, n)
	return grades[n]

## Pontos ligando dois lugares, inclusive pelas escadas.
func caminho(origem: Vector3, destino: Vector3) -> Array[Vector3]:
	var torre_o := torre_em(origem)
	var torre_d := torre_em(destino)
	var poco_o := no_poco(origem)
	var poco_d := no_poco(destino)
	var nivel_o := nivel(origem)
	var nivel_d := nivel(destino)
	if not poco_o and not poco_d and nivel_o == nivel_d:
		return grade(nivel_o).rota(origem, destino)

	var pontos: Array[Vector3] = []
	var atual := origem
	var mesma := torre_o != 0 and torre_o == torre_d
	if torre_o != 0 and (poco_o or nivel_o != Vector2i.ZERO or mesma):
		var e: Escada = escadas[torre_o]
		var s0: float
		if poco_o:
			s0 = e.projetar(origem)
		else:
			s0 = e.entradas[nivel_o.y]
			pontos += grade(nivel_o).rota(origem, e.ponto(s0))
		var s1 := 0.0
		if mesma:
			s1 = e.projetar(destino) if poco_d else e.entradas[nivel_d.y]
		pontos += e.trecho(s0, s1)
		atual = e.ponto(s1)
		if mesma:
			if not poco_d:
				pontos += grade(nivel_d).rota(atual, destino)
			return pontos

	if torre_d != 0 and (poco_d or nivel_d != Vector2i.ZERO):
		var e: Escada = escadas[torre_d]
		pontos += grade(Vector2i.ZERO).rota(atual, e.ponto(0.0))
		var s1: float = e.projetar(destino) if poco_d else e.entradas[nivel_d.y]
		pontos += e.trecho(0.0, s1)
		if not poco_d:
			pontos += grade(nivel_d).rota(e.ponto(s1), destino)
		return pontos
	return pontos + grade(Vector2i.ZERO).rota(atual, destino)


## A escada inteira de uma torre como uma linha só, do térreo ao 7º.
class Escada:
	var pontos: Array[Vector3] = []
	var marcos: Array[float] = [0.0]
	var entradas: Array[float] = []

	func _init(torre: int) -> void:
		var marcas: Array[int] = []
		for andar in ANDARES:
			var z := Mundo.z_andar(andar)
			var meio := z + PE_DIREITO / 2
			var topo := z + PE_DIREITO
			marcas.append(pontos.size())
			pontos.append(Mundo.ponto(torre, 22.1, 4.2, z))
			if andar < ANDARES - 1:
				for t in [[21.28, 4.6, z], [21.28, 5.0, z], [21.28, 7.7, meio], [21.28, 8.4, meio],
						[22.92, 8.4, meio], [22.92, 7.7, meio], [22.92, 5.0, topo], [22.92, 4.6, topo]]:
					pontos.append(Mundo.ponto(torre, t[0], t[1], t[2]))
		for i in pontos.size() - 1:
			marcos.append(marcos[-1] + pontos[i].distance_to(pontos[i + 1]))
		for m in marcas:
			entradas.append(marcos[m])

	func ponto(s: float) -> Vector3:
		for i in pontos.size() - 1:
			if s <= marcos[i + 1]:
				return pontos[i].lerp(pontos[i + 1], (s - marcos[i]) / (marcos[i + 1] - marcos[i]))
		return pontos[-1]

	func projetar(p: Vector3) -> float:
		var melhor := 1e9
		var s := 0.0
		for i in pontos.size() - 1:
			var q := Geometry3D.get_closest_point_to_segment(p, pontos[i], pontos[i + 1])
			var d := p.distance_to(q)
			if d < melhor:
				melhor = d
				s = marcos[i] + pontos[i].distance_to(q)
		return s

	func trecho(s0: float, s1: float) -> Array[Vector3]:
		var r: Array[Vector3] = []
		for i in pontos.size():
			if marcos[i] > minf(s0, s1) and marcos[i] < maxf(s0, s1):
				r.append(pontos[i])
		if s1 < s0:
			r.reverse()
		r.append(ponto(s1))
		return r


## Quadriculado de um nível, para o chefe desviar dos móveis (A* da Godot).
class Grade:
	const PASSO := 0.5
	var z: float
	var canto: Vector2
	var w: int
	var h: int
	var estrela := AStarGrid2D.new()

	func _init(mundo: Mundo, n: Vector2i) -> void:
		z = Mundo.z_andar(n.y) if n.x else 0.0
		var fim: Vector2
		if n.x:
			var xa := minf(n.x * RECUO, n.x * (RECUO + LARGURA))
			canto = Vector2(xa, -FRENTE)
			fim = Vector2(xa + LARGURA, FRENTE)
		else:
			canto = -LIMITE + Vector2.ONE
			fim = LIMITE - Vector2.ONE
		w = int((fim.x - canto.x) / PASSO)
		h = int((fim.y - canto.y) / PASSO)
		estrela.region = Rect2i(0, 0, w, h)
		estrela.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
		estrela.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
		estrela.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
		estrela.update()
		for c in mundo.solidos:
			if c.b.z > z + DEGRAU + Z_TERREO and c.a.z < z + ALTURA_CORPO:
				_marcar(c.a.x, c.a.y, c.b.x, c.b.y)
		for t in ([n.x] if n.x else [TORRE_A, TORRE_B]):
			var a: float = t * (RECUO + POCO[0])
			var b: float = t * (RECUO + POCO[2])
			_marcar(minf(a, b), POCO[1] + 0.3, maxf(a, b), POCO[3])

	func _marcar(x0: float, y0: float, x1: float, y1: float) -> void:
		var i0 := maxi(0, ceili((x0 - RAIO_CORPO - canto.x) / PASSO - 0.5))
		var i1 := mini(w - 1, floori((x1 + RAIO_CORPO - canto.x) / PASSO - 0.5))
		var j0 := maxi(0, ceili((y0 - RAIO_CORPO - canto.y) / PASSO - 0.5))
		var j1 := mini(h - 1, floori((y1 + RAIO_CORPO - canto.y) / PASSO - 0.5))
		if i1 >= i0 and j1 >= j0:
			estrela.fill_solid_region(Rect2i(i0, j0, i1 - i0 + 1, j1 - j0 + 1))

	func livre(c: Vector2i) -> bool:
		return c.x >= 0 and c.y >= 0 and c.x < w and c.y < h and not estrela.is_point_solid(c)

	func centro(c: Vector2i) -> Vector3:
		return Vector3(canto.x + (c.x + 0.5) * PASSO, canto.y + (c.y + 0.5) * PASSO, z)

	## Célula livre mais próxima, ou (-1, -1).
	func celula(p: Vector3) -> Vector2i:
		var c := Vector2i(int((p.x - canto.x) / PASSO), int((p.y - canto.y) / PASSO))
		var alvo := Vector3(p.x, p.y, z)
		for r in 12:
			var melhor := Vector2i(-1, -1)
			var menor := 1e9
			for i in range(c.x - r, c.x + r + 1):
				for j in range(c.y - r, c.y + r + 1):
					if maxi(absi(i - c.x), absi(j - c.y)) == r and livre(Vector2i(i, j)):
						var d := centro(Vector2i(i, j)).distance_to(alvo)
						if d < menor:
							menor = d
							melhor = Vector2i(i, j)
			if melhor.x >= 0:
				return melhor
		return Vector2i(-1, -1)

	func _reto(a: Vector2i, b: Vector2i) -> bool:
		var passos := maxi(absi(a.x - b.x), absi(a.y - b.y)) * 3
		for n in range(1, passos):
			if not livre(Vector2i((Vector2(a).lerp(Vector2(b), float(n) / passos)).round())):
				return false
		return true

	## Pontos até o destino; lista vazia se não houver caminho.
	func rota(origem: Vector3, destino: Vector3) -> Array[Vector3]:
		var r: Array[Vector3] = []
		var a := celula(origem)
		var b := celula(destino)
		if a.x < 0 or b.x < 0:
			return r
		var c := estrela.get_id_path(a, b)
		var i := 0
		while i < c.size() - 1:          # tira os pontos desnecessários
			var j := mini(c.size() - 1, i + 24)
			while j > i + 1 and not _reto(c[i], c[j]):
				j -= 1
			r.append(centro(c[j]))
			i = j
		if c.size() == 1:
			r.append(centro(c[0]))
		return r
