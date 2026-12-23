shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

// Verified CC0 2K Poly Haven concrete_floor_worn_001 PBR textures
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D roughness_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ao_tex : filter_linear_mipmap_anisotropic, repeat_enable;

uniform float uv_scale = 0.22;
uniform float normal_strength : hint_range(0.0, 2.0) = 0.92;
uniform float puddle_coverage : hint_range(0.0, 1.0) = 0.44;
uniform float puddle_roughness : hint_range(0.02, 0.25) = 0.032;
uniform vec3 concrete_tint : source_color = vec3(0.95, 0.94, 0.91);
uniform vec3 moss_tint : source_color = vec3(0.22, 0.31, 0.17);

varying vec3 world_pos;
varying vec3 world_normal;

float hash21(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(hash21(i + vec2(0.0, 0.0)), hash21(i + vec2(1.0, 0.0)), u.x),
		mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), u.x),
		u.y
	);
}

float fbm(vec2 p) {
	float v = 0.0;
	float a = 0.5;
	for (int i = 0; i < 4; i++) {
		v += a * vnoise(p);
		p = p * 2.03 + vec2(17.1, 31.7);
		a *= 0.5;
	}
	return v;
}

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	// World-space planar UV on top/bottom, side projection on vertical edges
	vec2 uv = world_pos.xz * uv_scale;
	if (abs(world_normal.y) < 0.5) {
		uv = (abs(world_normal.x) > abs(world_normal.z)) ? world_pos.zy * uv_scale : world_pos.xy * uv_scale;
	}

	// Second offset sample at low frequency to break up any tiling over 48m x 38m plaza
	vec2 uv2 = world_pos.xz * (uv_scale * 0.43) + vec2(3.7, 1.9);
	float blend_var = smoothstep(0.32, 0.68, fbm(world_pos.xz * 0.09));

	vec3 alb1 = texture(albedo_tex, uv).rgb;
	vec3 alb2 = texture(albedo_tex, uv2).rgb;
	vec3 albedo = mix(alb1, alb2, blend_var * 0.38) * concrete_tint;

	vec3 nrm_sample = texture(normal_tex, uv).rgb;
	float rough_base = mix(texture(roughness_tex, uv).r, texture(roughness_tex, uv2).r, blend_var * 0.35);
	float ao_base = texture(ao_tex, uv).r;

	// Subtle poured-concrete expansion joints every 4.8m
	vec2 grid = abs(fract(world_pos.xz / 4.8 + 0.5) - 0.5) * 4.8;
	float seam = 1.0 - smoothstep(0.012, 0.038, min(grid.x, grid.y));
	albedo *= mix(1.0, 0.72, seam * 0.75);
	ao_base *= mix(1.0, 0.65, seam * 0.75);

	// Macro coastal weathering & skate-tire grime
	float macro_grime = fbm(world_pos.xz * 0.14 + vec2(5.2, -2.4));
	albedo *= mix(0.86, 1.06, macro_grime);

	// Subtle coastal edge moss near plaza perimeter (|x| > 20.5 or z < -17.0)
	float edge_x = smoothstep(20.0, 23.8, abs(world_pos.x));
	float edge_n = smoothstep(-16.5, -19.8, world_pos.z);
	float edge_s = smoothstep(15.5, 18.4, world_pos.z);
	float edge_mask = clamp(max(edge_x, max(edge_n, edge_s)), 0.0, 1.0);
	float moss_n = smoothstep(0.42, 0.72, fbm(world_pos.xz * 0.55 + vec2(9.1, 4.3)));
	float moss_amt = edge_mask * moss_n * 0.52 * step(0.6, world_normal.y);
	albedo = mix(albedo, moss_tint * (0.75 + 0.4 * alb1.r), moss_amt);

	// Damp coastal rain-puddle patches (crisp Forward+ SSR & HDRI sky reflections!)
	float p_noise = fbm(world_pos.xz * 0.115 + vec2(-3.4, 8.2));
	float p_detail = vnoise(world_pos.xz * 0.48);
	float puddle_raw = p_noise * 0.82 + p_detail * 0.18;
	// Realistic PNW coastal rain puddles on horizontal concrete deck (FBM sits in ~0.35..0.68)
	float thresh = 0.61 - puddle_coverage * 0.16;
	float wet_ring = smoothstep(thresh - 0.055, thresh + 0.012, puddle_raw) * step(0.75, world_normal.y);
	float puddle = smoothstep(thresh, thresh + 0.032, puddle_raw) * step(0.75, world_normal.y);
	// Suppress puddles where moss is thick
	puddle *= (1.0 - moss_amt);
	wet_ring *= (1.0 - moss_amt * 0.7);

	// Wet concrete darkens richly and becomes mirror-smooth in standing puddles for crisp SSR!
	albedo *= mix(1.0, 0.66, wet_ring * 0.90);
	albedo *= mix(1.0, 0.68, puddle * 0.90);

	float final_rough = clamp(rough_base * 0.90 + moss_amt * 0.25, 0.36, 0.95);
	final_rough = mix(final_rough, 0.22, wet_ring * 0.82);
	final_rough = mix(final_rough, puddle_roughness, puddle);

	// Flatten surface normal inside standing water puddles for razor-sharp SSR sky/lamp/tree reflections
	vec3 flat_nrm = vec3(0.5, 0.5, 1.0);
	NORMAL_MAP = mix(nrm_sample, flat_nrm, puddle * 0.95);
	NORMAL_MAP_DEPTH = normal_strength * (1.0 - puddle * 0.92);

	ALBEDO = albedo;
	ROUGHNESS = final_rough;
	METALLIC = mix(0.0, 0.08, puddle);
	SPECULAR = mix(0.52, 0.96, puddle);
	AO = mix(1.0, ao_base, 0.72);
	AO_LIGHT_AFFECT = 0.62;
}
