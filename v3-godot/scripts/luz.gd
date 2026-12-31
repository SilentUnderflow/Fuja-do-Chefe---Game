class_name Luz
extends RefCounted
## Calcula a luz das lâmpadas uma vez só, na montagem do prédio.
## Assim o jogo tem poças de luz e cantos escuros sem pesar na placa de vídeo.

var grades := {}               ## Vector2i(torre, andar) -> luz a cada metro
var apagadas := {}             ## lâmpadas queimadas
var postes: Array[Vector2] = []

func _init() -> void:
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 13
	for torre in [Mundo.TORRE_A, Mundo.TORRE_B]:
		for andar in Mundo.ANDARES:
			var acesas: Array[Vector2] = []
			for u in [4, 9, 14]:
				for y in [-10, -5, 0, 5, 10]:
					if sorte.randf() < 0.3:
						apagadas[Vector4i(torre, andar, u, y)] = true
					else:
						acesas.append(Vector2(u, y))
			acesas.append_array([Vector2(20, -11), Vector2(20.5, 0), Vector2(21, 11)])
			var grade := PackedFloat32Array()
			for y in range(-14, 15):
				for u in 25:
					var soma := 0.1
					for l in acesas:
						soma += 0.85 / (1.0 + 0.32 * l.distance_squared_to(Vector2(u, y)))
					grade.append(minf(soma, 1.4))
			grades[Vector2i(torre, andar)] = grade

func em(p: Vector3, normal: Vector3) -> Vector2:
	"""x = luz das lâmpadas, y = quanto o céu ilumina."""
	var u := absf(p.x) - Mundo.RECUO
	var ay := absf(p.y)
	if u < -0.01 or u > 24.01 or ay > 14.01 or p.z > 25.2:
		var l := 0.0
		if p.z < 6.0:
			var q := Vector2(p.x, p.y)
			for poste in postes:
				var d := q.distance_squared_to(poste)
				if d < 90.0:
					l += 0.9 / (1.0 + 0.16 * d)
		return Vector2(minf(l, 1.3), 1.0 if normal.z > -0.5 else 0.45)
	var andar := clampi(floori((p.z - 0.04) / Mundo.PE_DIREITO), 0, Mundo.ANDARES - 1)
	var grade: PackedFloat32Array = grades[Vector2i(1 if p.x > 0 else -1, andar)]
	var i := clampi(int(u), 0, 23)
	var j := clampi(int(p.y + 14.0), 0, 27)
	var fu := clampf(u - i, 0.0, 1.0)
	var fv := clampf(p.y + 14.0 - j, 0.0, 1.0)
	var k := j * 25 + i
	var lamp := lerpf(lerpf(grade[k], grade[k + 1], fu), lerpf(grade[k + 25], grade[k + 26], fu), fv)
	if normal.z < -0.5:
		lamp *= 0.55
	var ceu := maxf(0.0, 0.5 - minf(u, 14.0 - ay) * 0.12)
	if u < 0.12 or ay > 13.92 or u > 23.95:
		ceu = 1.0
	return Vector2(lamp, ceu)
