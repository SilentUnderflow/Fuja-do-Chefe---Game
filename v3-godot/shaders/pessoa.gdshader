shader_type spatial;
render_mode unshaded, fog_disabled, cull_disabled, world_vertex_coords;
#include "luz.gdshaderinc"
// Folha com 3 colunas (frente, lado, costas) e uma linha por quadro da animação.
uniform sampler2D folha : filter_nearest;
uniform float linhas = 1.0;
uniform float linha = -1.0;           // -1 = alterna sozinho entre 2 quadros
uniform float direcao = 0.0;
uniform vec2 luz = vec2(-1.0);        // x = lâmpada, y = céu; -1 = usa a cor do vértice
uniform vec3 tinta = vec3(1.0);
varying vec3 ponto;
varying vec2 cel;

void vertex() {
	vec3 c = VERTEX;
	vec3 cam = INV_VIEW_MATRIX[3].xyz;
	vec2 d = normalize(cam.xz - c.xz + vec2(0.0001));
	float rel = atan(-d.x, -d.y) - (UV2.x + direcao);
	rel = mod(rel + PI, TAU) - PI;
	float coluna = abs(rel) < 0.85 ? 0.0 : (abs(rel) > 2.3 ? 2.0 : 1.0);
	float u = (coluna == 1.0 && rel > 0.0) ? 1.0 - UV.x : UV.x;
	float l = linha >= 0.0 ? linha : UV2.y + mod(floor(TIME * 4.0 + c.x * 3.0 + c.z), 2.0);
	cel = vec2((coluna + clamp(u, 0.01, 0.99)) / 3.0, (l + clamp(UV.y, 0.005, 0.995)) / linhas);
	vec3 direita = vec3(d.y, 0.0, -d.x);
	VERTEX = c + direita * (UV.x - 0.5) * 1.44 + vec3(0.0, (1.0 - UV.y) * 1.92 - 0.06, 0.0);
	ponto = VERTEX;
}

void fragment() {
	vec4 t = texture(folha, cel);
	if (t.a < 0.5) discard;
	vec2 l = luz.x < 0.0 ? COLOR.rg : luz;
	vec3 total = max(luz_total(l.x, l.y, ponto), vec3(0.13)) * 1.12;
	ALBEDO = para_tela(com_neblina(t.rgb * tinta * total, ponto, CAMERA_POSITION_WORLD));
}
