shader_type sky;
#include "res://shaders/noise.gdshaderinc"
uniform vec3 top_color : source_color = vec3(0.25, 0.5, 0.85);
uniform vec3 horizon_color : source_color = vec3(0.75, 0.88, 0.96);
uniform float cloud_cover = 0.45;
uniform float aurora = 0.0;

void sky() {
	float up = clamp(EYEDIR.y, 0.0, 1.0);
	vec3 col = mix(horizon_color, top_color, pow(up, 0.55));
	vec2 uv = EYEDIR.xz / (up + 0.18);
	float c = fbm(uv * 1.6 + vec2(TIME * 0.012, 0.0));
	float cloud = smoothstep(1.0 - cloud_cover, 1.15 - cloud_cover * 0.7, c) * smoothstep(0.0, 0.15, up);
	// two flat tones give a painted look
	vec3 cloud_col = mix(horizon_color, vec3(1.0), smoothstep(0.55, 0.75, fbm(uv * 3.0)) * 0.6 + 0.2);
	col = mix(col, cloud_col, cloud * 0.85);
	if (aurora > 0.0) {
		float wave = fbm(vec2(uv.x * 1.2 + TIME * 0.05, uv.y * 0.3));
		float band = exp(-pow((uv.y * 0.8 + wave * 2.0 - 1.0) * 2.5, 2.0));
		float rays = 0.6 + 0.4 * vnoise(vec2(uv.x * 14.0 + TIME * 0.3, 0.0));
		col += mix(vec3(0.1, 0.9, 0.55), vec3(0.5, 0.3, 0.9), wave) * band * rays * aurora * smoothstep(0.05, 0.35, up);
	}
	if (LIGHT0_ENABLED) {
		float d = max(dot(EYEDIR, LIGHT0_DIRECTION), 0.0);
		col += LIGHT0_COLOR * (pow(d, 900.0) * 2.0 + pow(d, 12.0) * 0.15) * (1.0 - cloud);
	}
	COLOR = col;
}
