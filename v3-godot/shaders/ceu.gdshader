shader_type spatial;
render_mode unshaded, fog_disabled, cull_front, depth_draw_never;
#include "luz.gdshaderinc"
uniform vec3 topo = vec3(0.2, 0.2, 0.4);
uniform float limpo = 1.0;            // 1 = aparecem o sol e as estrelas
uniform vec3 nuvem = vec3(0.9, 0.5, 0.4);
varying vec3 dir;

float ruido(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	vec4 h = fract(sin(vec4(dot(i, vec2(127.1, 311.7)), dot(i + vec2(1, 0), vec2(127.1, 311.7)),
		dot(i + vec2(0, 1), vec2(127.1, 311.7)), dot(i + vec2(1, 1), vec2(127.1, 311.7)))) * 43758.5);
	return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y);
}

void vertex() { dir = VERTEX; }

void fragment() {
	vec3 d = normalize(dir);
	float h = max(d.y, 0.0);
	vec3 base = g_neblina + vec3(g_raio * 0.35);
	vec3 c = mix(base, topo + vec3(g_raio * 0.6), smoothstep(0.03, 0.75, h));
	vec2 p = d.xz / (h + 0.18) * 1.6 + vec2(TIME * 0.012, 0.0);
	float n = ruido(p) * 0.6 + ruido(p * 2.3) * 0.4;
	c = mix(c, nuvem + vec3(g_raio), smoothstep(0.5, 0.72, n) * smoothstep(0.04, 0.3, h) * 0.75);
	float sol = dot(d, normalize(vec3(-0.35, 0.2, -1.0)));
	c = mix(c, vec3(1.0, 0.82, 0.5), smoothstep(0.985, 0.99, sol) * limpo);
	c += vec3(0.35, 0.16, 0.05) * pow(max(sol, 0.0), 14.0) * limpo;
	ALBEDO = para_tela(c);
}
