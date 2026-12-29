shader_type spatial;
render_mode blend_mix, cull_disabled, unshaded;
#include "res://shaders/noise.gdshaderinc"
uniform vec3 tint : source_color = vec3(0.55, 0.8, 0.95);
void fragment() {
	float n = fbm(vec2(UV.x * 14.0, UV.y * 3.0 - TIME * 3.2));
	float foam = smoothstep(0.5, 0.75, n) + smoothstep(0.8, 1.0, UV.y);
	ALBEDO = mix(tint, vec3(1.0), clamp(foam, 0.0, 1.0));
	ALPHA = (0.55 + 0.45 * clamp(foam, 0.0, 1.0)) * smoothstep(0.0, 0.12, UV.x) * smoothstep(0.0, 0.12, 1.0 - UV.x);
}
