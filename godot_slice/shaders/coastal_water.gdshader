shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform vec4 deep_color : source_color = vec4(0.035, 0.115, 0.165, 1.0);
uniform vec4 shallow_color : source_color = vec4(0.085, 0.225, 0.265, 1.0);
uniform vec4 horizon_tint : source_color = vec4(0.45, 0.58, 0.68, 1.0);
uniform float roughness_val : hint_range(0.02, 0.5) = 0.09;
uniform float wave_scale = 0.085;
uniform float wave_speed = 0.35;

varying vec3 world_pos;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(hash(i + vec2(0.0, 0.0)), hash(i + vec2(1.0, 0.0)), u.x),
		mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x),
		u.y
	);
}

float wave_h(vec2 xz, float t) {
	float h = 0.0;
	h += vnoise(xz * wave_scale + vec2(t * 0.6, t * 0.25)) * 0.55;
	h += vnoise(xz * (wave_scale * 2.4) + vec2(-t * 0.45, t * 0.5)) * 0.30;
	h += vnoise(xz * (wave_scale * 5.5) + vec2(t * 0.8, -t * 0.6)) * 0.15;
	return h;
}

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float t = TIME * wave_speed;
	float eps = 0.35;
	float h0 = wave_h(world_pos.xz, t);
	float hx = wave_h(world_pos.xz + vec2(eps, 0.0), t);
	float hz = wave_h(world_pos.xz + vec2(0.0, eps), t);
	vec3 n_world = normalize(vec3((h0 - hx) * 0.65, 1.0, (h0 - hz) * 0.65));
	NORMAL = normalize((VIEW_MATRIX * vec4(n_world, 0.0)).xyz);

	float fresnel = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.6);
	float shore = clamp(1.0 - abs(world_pos.z + 22.0) / 34.0, 0.0, 1.0);
	vec3 base = mix(deep_color.rgb, shallow_color.rgb, shore * 0.72);
	ALBEDO = mix(base, horizon_tint.rgb, fresnel * 0.28);
	METALLIC = 0.18;
	ROUGHNESS = mix(roughness_val, 0.22, shore * 0.30);
	SPECULAR = 0.82;
}
