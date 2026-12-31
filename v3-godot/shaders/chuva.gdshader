shader_type spatial;
render_mode unshaded, fog_disabled, cull_disabled, depth_draw_never, blend_mix, world_vertex_coords;
#include "luz.gdshaderinc"
global uniform float g_chuva;
varying vec3 ponto;

void vertex() {
	// Cada gota tem uma posição fixa que se repete em volta da câmera.
	vec3 cam = INV_VIEW_MATRIX[3].xyz;
	vec3 caixa = vec3(22.0, 13.0, 22.0);
	vec3 p = vec3(UV2.x * 22.0, COLOR.r * 13.0 - TIME * 17.0, UV2.y * 22.0);
	p = cam - caixa * 0.5 + mod(p - cam + caixa * 0.5, caixa);
	vec2 d = normalize(cam.xz - p.xz + vec2(0.001));
	VERTEX = p + vec3(d.y, 0.0, -d.x) * (UV.x - 0.5) * 0.035 + vec3(0.06, 0.75, 0.0) * UV.y;
	ponto = p;
}

void fragment() {
	if (dentro(ponto) && ponto.y < 27.0) discard;
	ALBEDO = para_tela(g_neblina * 1.4 + vec3(0.22 + g_raio * 0.5));
	ALPHA = 0.42 * g_chuva;
}
