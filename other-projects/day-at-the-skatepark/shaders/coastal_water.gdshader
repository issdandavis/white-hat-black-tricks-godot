shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform vec4 deep_color : source_color = vec4(0.025, 0.095, 0.145, 1.0);
uniform vec4 shallow_color : source_color = vec4(0.065, 0.205, 0.245, 1.0);
uniform vec4 horizon_tint : source_color = vec4(0.48, 0.60, 0.70, 1.0);
uniform float roughness_val : hint_range(0.02, 0.4) = 0.055;
uniform float wave_scale = 0.09;
uniform float wave_speed = 0.32;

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
	// Dual-scroll primary swell + cross-chop + capillary wind ripples
	h += vnoise(xz * wave_scale + vec2(t * 0.55, t * 0.24)) * 0.46;
	h += vnoise(xz * (wave_scale * 2.15) + vec2(-t * 0.42, t * 0.48)) * 0.28;
	h += vnoise(xz * (wave_scale * 4.8) + vec2(t * 0.75, -t * 0.52)) * 0.16;
	h += vnoise(xz * (wave_scale * 11.5) + vec2(-t * 0.95, -t * 0.65)) * 0.10;
	return h;
}

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float t = TIME * wave_speed;
	float dist = length(world_pos.xz);
	float eps = mix(0.22, 0.65, clamp(dist / 300.0, 0.0, 1.0));
	float h0 = wave_h(world_pos.xz, t);
	float hx = wave_h(world_pos.xz + vec2(eps, 0.0), t);
	float hz = wave_h(world_pos.xz + vec2(0.0, eps), t);
	float slope_gain = mix(0.72, 0.38, clamp(dist / 350.0, 0.0, 1.0));
	vec3 n_world = normalize(vec3((h0 - hx) * slope_gain, 1.0, (h0 - hz) * slope_gain));
	NORMAL = normalize((VIEW_MATRIX * vec4(n_world, 0.0)).xyz);

	float fresnel = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0);
	float shore = clamp(1.0 - abs(world_pos.z + 22.5) / 28.0, 0.0, 1.0);
	float foam_band = smoothstep(0.76, 0.96, shore) * smoothstep(0.42, 0.72, h0);

	vec3 base = mix(deep_color.rgb, shallow_color.rgb, shore * 0.75);
	base = mix(base, vec3(0.82, 0.88, 0.90), foam_band * 0.38);
	ALBEDO = mix(base, horizon_tint.rgb, fresnel * 0.22);
	METALLIC = 0.08;
	ROUGHNESS = mix(roughness_val, 0.28, foam_band * 0.65 + shore * 0.14);
	SPECULAR = 0.92;
}
