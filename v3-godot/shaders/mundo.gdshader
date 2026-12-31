shader_type spatial;
render_mode unshaded, fog_disabled;
#include "luz.gdshaderinc"
uniform sampler2DArray texturas : repeat_enable, filter_nearest_mipmap;
varying vec3 ponto;

void vertex() {
	ponto = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	// UV2.x = textura; UV2.y = luz de lâmpada (até 1.5), 2 = brilho fixo, 3 = lâmpada do teto
	vec4 t = texture(texturas, vec3(UV, floor(UV2.x + 0.5)));
	vec3 c = COLOR.rgb * t.rgb;
	if (UV2.y > 2.5) {
		c *= mix(0.1, 1.0, g_energia);
	} else if (UV2.y < 1.75) {
		c = t.a < 0.6 ? t.rgb * 0.9 : c * luz_total(UV2.y, COLOR.a, ponto);
	}
	ALBEDO = para_tela(com_neblina(c, ponto, CAMERA_POSITION_WORLD));
}
