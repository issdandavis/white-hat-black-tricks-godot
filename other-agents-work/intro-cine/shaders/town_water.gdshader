// Harbor End water (v6 art direction, original). Storybook harbour: deep
// teal-blue, soft rolling ripples (procedural, no textures), brighter shallow
// tint near the seawall, sky reflection at grazing angles via fresnel.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, specular_schlick_ggx;

uniform vec3 deep_color : source_color = vec3(0.07, 0.27, 0.36);
uniform vec3 shallow_color : source_color = vec3(0.16, 0.5, 0.55);
uniform float shore_z = 80.0;          // world z of the seawall (water lies south of it)
uniform float shallow_m = 45.0;
uniform float wave_m = 9.0;
uniform float wave_strength = 0.35;

varying vec3 wp;

float h21(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vn(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y);
}
float waves(vec2 p, float t) {
	return vn(p / wave_m + vec2(t * 0.05, t * 0.03)) * 0.6 + vn(p / (wave_m * 0.37) - vec2(t * 0.08, -t * 0.05)) * 0.4;
}

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float t = TIME;
	float e = 0.6;
	float h0 = waves(wp.xz, t);
	float hx = waves(wp.xz + vec2(e, 0.0), t);
	float hz = waves(wp.xz + vec2(0.0, e), t);
	vec3 n = normalize(vec3((h0 - hx) * wave_strength * 6.0, 1.0, (h0 - hz) * wave_strength * 6.0));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	float shallow = clamp(1.0 - (wp.z - shore_z) / shallow_m, 0.0, 1.0);
	vec3 col = mix(deep_color, shallow_color, shallow * 0.8);
	col *= 0.9 + 0.2 * h0;
	ALBEDO = col;
	ROUGHNESS = 0.06;
	METALLIC = 0.0;
	SPECULAR = 0.6;
	// a whisper of light inside the water so it never goes black at night
	EMISSION = deep_color * 0.12;
}
