shader_type spatial;
#include "res://shaders/noise.gdshaderinc"
varying vec2 wpos;
void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz; }
void fragment() {
	vec2 flow = vec2(TIME * 0.08, TIME * 0.03);
	float n = fbm(wpos * 0.5 + flow + fbm(wpos * 0.8 - flow));
	float crust = smoothstep(0.42, 0.62, n);
	ALBEDO = mix(vec3(0.3, 0.03, 0.0), vec3(0.06, 0.045, 0.045), crust);
	EMISSION = mix(vec3(1.0, 0.42, 0.04), vec3(0.6, 0.05, 0.0), smoothstep(0.2, 0.45, n)) * (1.0 - crust) * 2.2;
	ROUGHNESS = 0.9;
}
