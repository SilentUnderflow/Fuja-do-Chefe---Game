shader_type spatial;
render_mode unshaded, fog_disabled, cull_disabled, depth_draw_never, blend_mix;
#include "luz.gdshaderinc"
global uniform float g_chuva;
varying vec3 ponto;

void vertex() { ponto = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	float col = floor((ponto.x + ponto.z) * 9.0);
	float sorte = fract(sin(col * 12.99) * 43758.5);
	float gota = step(0.93, fract(ponto.y * 0.6 + TIME * (0.25 + sorte) + sorte * 7.0)) * step(0.45, sorte) * g_chuva;
	vec3 c = (g_ceu + vec3(g_raio)) * vec3(0.55, 0.75, 0.85) + vec3(gota * 0.25);
	ALBEDO = para_tela(com_neblina(c, ponto, CAMERA_POSITION_WORLD));
	ALPHA = 0.2 + gota * 0.35;
}
