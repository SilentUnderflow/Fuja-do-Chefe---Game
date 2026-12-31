// Luz e neblina usadas por todos os materiais. O script clima.gd controla os valores.
global uniform vec3 g_ceu;
global uniform vec3 g_lampada;
global uniform vec3 g_neblina;
global uniform vec3 g_neblina_dentro;
global uniform vec2 g_densidade;      // x = fora, y = dentro das torres
global uniform float g_lanterna;
global uniform vec3 g_lant_pos;
global uniform vec3 g_lant_dir;
global uniform float g_raio;
global uniform float g_energia;

bool dentro(vec3 p) {
	return abs(abs(p.x) - 32.0) < 12.1 && abs(p.z) < 14.1;
}

vec3 luz_total(float lampada, float ceu, vec3 p) {
	vec3 l = g_lampada * lampada * mix(0.12, 1.0, g_energia) + (g_ceu + vec3(g_raio)) * ceu;
	vec3 d = p - g_lant_pos;
	float dist = length(d) + 0.001;
	float cone = smoothstep(0.78, 0.94, dot(d / dist, g_lant_dir));
	l += vec3(1.0, 0.92, 0.72) * g_lanterna * (cone * 0.95 / (1.0 + dist * dist * 0.022) + 0.16 / (1.0 + dist * dist * 0.3));
	return l;
}

vec3 com_neblina(vec3 c, vec3 p, vec3 camera) {
	float d = distance(p, camera);
	bool interno = dentro(p) && dentro(camera);
	float k = d * (interno ? g_densidade.y : g_densidade.x);
	return mix(c, interno ? g_neblina_dentro : g_neblina + vec3(g_raio * 0.35), 1.0 - exp(-k * k));
}

vec3 para_tela(vec3 c) {
	return clamp(c, 0.0, 1.0);
}
