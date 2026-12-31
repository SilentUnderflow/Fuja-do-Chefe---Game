class_name Malha
extends RefCounted
## Constrói modelos 3D por código. Tudo de uma mesma Malha vira um objeto só
## para a placa de vídeo, o que deixa o jogo leve.
##
## Medidas do jogo: x e y no chão, z para cima. A conversão para a Godot
## (y para cima) acontece só aqui, na função g().

const TRECHO := 2.6            ## faces maiores são divididas, para a luz variar nelas

var v := PackedVector3Array()
var cores := PackedColorArray()
var uv := PackedVector2Array()
var uv2 := PackedVector2Array()
var idx := PackedInt32Array()
var luz: Luz                   ## de onde vem a luz fixa de cada vértice

static func g(p: Vector3) -> Vector3:
	return Vector3(p.x, p.z, -p.y)

func vertice(p: Vector3, cor: Color, normal: Vector3, brilho: int, tex_uv: Vector2) -> void:
	v.append(Vector3(p.x, p.z, -p.y))
	uv.append(tex_uv)
	if brilho:
		cores.append(Color(cor.r, cor.g, cor.b, 1.0))
		uv2.append(Vector2(cor.a, brilho))
	else:
		var l := luz.em(p, normal)
		var tom := 0.8 + 0.2 * normal.z + 0.08 * normal.x - 0.07 * normal.y
		cores.append(Color(cor.r * tom, cor.g * tom, cor.b * tom, l.y))
		uv2.append(Vector2(cor.a, l.x))

func quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, cor: Color, brilho := 0) -> void:
	var n := (b - a).cross(d - a)
	if n.length_squared() < 1e-12:
		n = (c - b).cross(d - b)
	n = n.normalized()
	var nu := 1
	var nv := 1
	if not brilho:
		nu = maxi(1, ceili(a.distance_to(b) / TRECHO))
		nv = maxi(1, ceili(a.distance_to(d) / TRECHO))
	var k := v.size()
	for j in nv + 1:
		var e := a.lerp(d, float(j) / nv)
		var f := b.lerp(c, float(j) / nv)
		for i in nu + 1:
			var p := e.lerp(f, float(i) / nu)
			var t: Vector2
			if absf(n.z) > 0.6:
				t = Vector2(p.x, -p.y) * 0.5
			elif absf(n.x) > absf(n.y):
				t = Vector2(p.y, -p.z) * 0.5
			else:
				t = Vector2(p.x, -p.z) * 0.5
			vertice(p, cor, n, brilho, t)
	for j in nv:
		for i in nu:
			var o := k + j * (nu + 1) + i
			idx.append_array(PackedInt32Array([o, o + nu + 2, o + 1, o, o + nu + 1, o + nu + 2]))

func caixa(p0: Vector3, p1: Vector3, cor: Color, brilho := 0) -> void:
	var m := p0.min(p1)
	var n := p0.max(p1)
	var a := Vector3(m.x, m.y, m.z)
	var b := Vector3(n.x, m.y, m.z)
	var c := Vector3(n.x, n.y, m.z)
	var d := Vector3(m.x, n.y, m.z)
	var e := Vector3(m.x, m.y, n.z)
	var f := Vector3(n.x, m.y, n.z)
	var h := Vector3(n.x, n.y, n.z)
	var i := Vector3(m.x, n.y, n.z)
	quad(e, f, h, i, cor, brilho)
	quad(d, c, b, a, cor, brilho)
	quad(a, b, f, e, cor, brilho)
	quad(b, c, h, f, cor, brilho)
	quad(c, d, i, h, cor, brilho)
	quad(d, a, e, i, cor, brilho)

func piso(x0: float, y0: float, x1: float, y1: float, z: float, cor: Color) -> void:
	quad(Vector3(x0, y0, z), Vector3(x1, y0, z), Vector3(x1, y1, z), Vector3(x0, y1, z), cor)

func cilindro(cx: float, cy: float, z0: float, z1: float, r0: float, r1: float, cor: Color, lados := 8, topo := true) -> void:
	for i in lados:
		var a := Vector2.from_angle(TAU * i / lados)
		var b := Vector2.from_angle(TAU * (i + 1) / lados)
		var q0 := Vector3(cx + a.x * r1, cy + a.y * r1, z1)
		var q1 := Vector3(cx + b.x * r1, cy + b.y * r1, z1)
		quad(Vector3(cx + a.x * r0, cy + a.y * r0, z0), Vector3(cx + b.x * r0, cy + b.y * r0, z0), q1, q0, cor)
		if topo and r1 > 0.0:
			quad(Vector3(cx, cy, z1), q0, q1, Vector3(cx, cy, z1), cor)

func anel(cx: float, cy: float, r0: float, r1: float, z: float, cor: Color, lados := 40) -> void:
	for i in lados:
		var a := Vector2.from_angle(TAU * i / lados)
		var b := Vector2.from_angle(TAU * (i + 1) / lados)
		quad(Vector3(cx + a.x * r0, cy + a.y * r0, z), Vector3(cx + a.x * r1, cy + a.y * r1, z),
			Vector3(cx + b.x * r1, cy + b.y * r1, z), Vector3(cx + b.x * r0, cy + b.y * r0, z), cor)

func esfera(centro: Vector3, r: Vector3, cor: Color, lados := 7, brilho := 0) -> void:
	var meia := lados / 2 + 1
	var k := v.size()
	for i in meia + 1:
		var lat := -PI / 2 + PI * i / meia
		for j in lados + 1:
			var lon := TAU * j / lados
			var n := Vector3(cos(lat) * cos(lon), cos(lat) * sin(lon), sin(lat))
			vertice(centro + n * r, cor, n, brilho, Vector2(float(j) / lados * 2.0, -float(i) / meia))
	for i in meia:
		for j in lados:
			var a := k + i * (lados + 1) + j
			var b := a + lados + 1
			idx.append_array(PackedInt32Array([a, b + 1, a + 1, a, b, b + 1]))

func criar_no(pai: Node, material: Material, nome := "malha") -> MeshInstance3D:
	var no := MeshInstance3D.new()
	no.name = nome
	if v.size():
		var dados := []
		dados.resize(Mesh.ARRAY_MAX)
		dados[Mesh.ARRAY_VERTEX] = v
		dados[Mesh.ARRAY_COLOR] = cores
		dados[Mesh.ARRAY_TEX_UV] = uv
		dados[Mesh.ARRAY_TEX_UV2] = uv2
		dados[Mesh.ARRAY_INDEX] = idx
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, dados)
		no.mesh = m
		no.material_override = material
	no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	pai.add_child(no)
	return no
