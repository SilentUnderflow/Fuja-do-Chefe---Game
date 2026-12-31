shader_type canvas_item;
// Efeito final: poucas cores com pontilhado, granulado e cantos escuros.
uniform float niveis = 26.0;
uniform float granulado = 0.035;
uniform float susto = 0.0;            // 0 a 1: bordas vermelhas durante a perseguição

const int BAYER[16] = int[16](0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5);

void fragment() {
	vec2 tam = 1.0 / TEXTURE_PIXEL_SIZE;
	ivec2 px = ivec2(UV * tam);
	vec3 c = texture(TEXTURE, UV).rgb;
	float g = fract(sin(dot(vec2(px) + floor(TIME * 12.0) * 7.3, vec2(12.9898, 78.233))) * 43758.5453) - 0.5;
	c += g * granulado;
	float b = (float(BAYER[(px.x & 3) + (px.y & 3) * 4]) + 0.5) / 16.0 - 0.5;
	c = floor(c * niveis + 0.5 + b * 0.9) / niveis;
	vec2 m = UV - 0.5;
	float v = dot(m, m);
	c *= 1.0 - v * 0.75;
	c = mix(c, vec3(0.65, 0.05, 0.05), clamp(v * 2.2 - 0.25, 0.0, 1.0) * susto);
	COLOR = vec4(c, 1.0);
}
