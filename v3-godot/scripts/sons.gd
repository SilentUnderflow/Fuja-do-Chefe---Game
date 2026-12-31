class_name Sons
extends Node

const NOMES := ["agua", "ding", "passo", "ronco", "grito", "premio", "chuva", "vento", "trovao", "tecla", "mensagem", "item", "tensao", "perseguicao"]
const REPETEM := ["agua", "ronco", "chuva", "vento", "tensao", "perseguicao"]
var tocadores := {}

func _ready() -> void:
	for nome: String in NOMES:
		var t := AudioStreamPlayer.new()
		var som: AudioStreamWAV = load("res://sons/%s.wav" % nome)
		if nome in REPETEM:
			som.loop_mode = AudioStreamWAV.LOOP_FORWARD
			som.loop_end = int(som.get_length() * som.mix_rate)
		t.stream = som
		add_child(t)
		tocadores[nome] = t

func tocar(nome: String, volume := 1.0) -> void:
	if volume > 0.01:
		tocadores[nome].volume_db = linear_to_db(minf(1.0, volume))
		tocadores[nome].play()

## Mantém um som em repetição; volume 0 desliga aos poucos.
func continuo(nome: String, volume: float, dt: float) -> void:
	var t: AudioStreamPlayer = tocadores[nome]
	var v := move_toward(db_to_linear(t.volume_db) if t.playing else 0.0, volume, dt * 1.2)
	if v <= 0.005:
		t.stop()
		return
	t.volume_db = linear_to_db(v)
	if not t.playing:
		t.play()
