shader_type spatial;
render_mode blend_mix, cull_back;
#include "res://shaders/noise.gdshaderinc"
uniform vec3 shallow : source_color = vec3(0.2, 0.65, 0.7);
uniform vec3 deep : source_color = vec3(0.04, 0.2, 0.36);
uniform float wave_height = 0.12;
varying vec2 wpos;

float height(vec2 p) {
	return (sin(p.x * 0.9 + TIME * 1.3) + sin(p.y * 1.3 - TIME) + sin((p.x + p.y) * 0.5 + TIME * 0.7)) / 3.0;
}

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
	float h = height(wpos);
	float e = 0.2;
	VERTEX.y += h * wave_height;
	NORMAL = normalize(vec3((h - height(wpos + vec2(e, 0.0))) * wave_height, e, (h - height(wpos + vec2(0.0, e))) * wave_height));
}

void fragment() {
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	float foam = smoothstep(0.72, 0.8, fbm(wpos * 0.9 + vec2(TIME * 0.12, TIME * 0.07)));
	ALBEDO = mix(mix(deep, shallow, f), vec3(0.95), foam * 0.6);
	ROUGHNESS = 0.08;
	ALPHA = mix(0.78, 0.95, f);
}
