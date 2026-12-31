extends SceneTree
## Base dos testes. Exemplo de uso, dentro da pasta v3-godot:
##   Godot_console.exe --headless --path . -s testes/caminhos.gd
var j
var ok := 0
var falhas := 0

func _initialize() -> void:
	seed(1)
	_abrir()

func _abrir() -> void:
	j = load("res://jogo.tscn").instantiate()
	j.automatico = false
	root.add_child(j)
	await j.pronto
	await testar()
	print("RESULTADO: %d certos, %d falhas" % [ok, falhas])
	quit(1 if falhas else 0)

func testar() -> void:
	pass

func conferir(certo: bool, nome: String) -> void:
	if certo:
		ok += 1
	else:
		falhas += 1
		print("FALHOU: ", nome)

## Anda com a colisão de verdade seguindo um caminho. Devolve onde parou.
func seguir(p: Vector3, caminho: Array[Vector3]) -> Vector3:
	for alvo in caminho:
		for i in 900:
			var d := Vector2(alvo.x - p.x, alvo.y - p.y)
			if d.length() < 0.12:
				break
			p = j.mundo.mover(p, d.limit_length(0.1))
			var chao: float = j.mundo.chao(p)
			p.z = maxf(chao, p.z - 0.12) if p.z > chao else chao
	return p
