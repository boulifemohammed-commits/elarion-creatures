shader_type spatial;
render_mode cull_disabled;
uniform vec3 base_color : source_color = vec3(0.16, 0.34, 0.12);
uniform vec3 tip_color : source_color = vec3(0.62, 0.8, 0.3);
uniform float strength = 0.25;
varying float tip;
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	tip = 1.0 - UV.y;
	float gust = sin(TIME * 1.7 + w.x * 0.45 + w.z * 0.3) + 0.4 * sin(TIME * 4.1 + w.x * 1.9);
	VERTEX.x += gust * strength * tip * tip;
}
void fragment() {
	// taper each quad into a blade
	if (abs(UV.x - 0.5) > (UV.y * 0.45 + 0.03)) {
		discard;
	}
	ALBEDO = mix(base_color, tip_color, tip);
	ROUGHNESS = 0.9;
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
}
