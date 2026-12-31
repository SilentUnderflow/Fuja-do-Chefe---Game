shader_type spatial;
render_mode unshaded, fog_disabled, cull_disabled, depth_draw_never, blend_mix;
#include "luz.gdshaderinc"
uniform sampler2D textura : repeat_enable, filter_nearest;
varying vec3 ponto;

void vertex() { ponto = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	vec4 t = texture(textura, UV - vec2(0.0, floor(TIME * 14.0) / 14.0 * 0.9));
	vec3 l = luz_total(0.35, 0.95, ponto) + vec3(0.12);
	ALBEDO = para_tela(com_neblina(t.rgb * l, ponto, CAMERA_POSITION_WORLD));
	ALPHA = t.a * exp(-pow(distance(ponto, CAMERA_POSITION_WORLD) * g_densidade.x, 2.0));
}
