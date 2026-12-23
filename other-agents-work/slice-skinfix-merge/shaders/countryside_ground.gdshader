// Looks pass §6 (LOOKS_PASS_FIRST_DAY): countryside ground. Original.
// Grass = leafy_grass (CC0) divided by its own mean, two scales (2.0 m + 7.4 m at 40%), tinted by
// four grass hexes mixed with 3 fbm layers on a 35 m macro scale. Roads = grass_path_3 (CC0) with a
// soft, ragged edge (blend 0.9 m, +/-0.6 m wobble) and a grassy crown, all by shader (no road meshes).
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform sampler2D grass_alb : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grass_nor : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D grass_rgh : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform sampler2D path_alb : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D path_nor : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D path_rgh : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform vec3 grass_mean = vec3(0.315, 0.232, 0.103);   // linear mean of the grass map
uniform vec3 path_mean = vec3(0.177, 0.141, 0.077);
uniform vec3 g1 : source_color = vec3(0.400, 0.561, 0.329);   // #668F54
uniform vec3 g2 : source_color = vec3(0.341, 0.522, 0.302);   // #57854D
uniform vec3 g3 : source_color = vec3(0.549, 0.580, 0.322);   // #8C9452 dry
uniform vec3 g4 : source_color = vec3(0.451, 0.600, 0.380);   // #739961 bright
uniform vec3 path_col : source_color = vec3(0.541, 0.416, 0.290);   // #8A6A4A
uniform float macro_m = 35.0;
uniform float half_w = 2.0;          // road half width (Outskirts.ROAD_W / 2)
uniform float blend_w = 0.9;
uniform vec4 segs[12];               // xy = a, zw = b (world xz)
uniform int seg_count = 0;
uniform vec4 discs[10];              // xy = centre, z = radius (crossroads / node circles)
uniform int disc_count = 0;

varying vec3 wp;

float h21(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vn(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y);
}
float fbm(vec2 p) { return vn(p) * 0.5 + vn(p * 2.03 + 7.1) * 0.3 + vn(p * 4.1 + 3.7) * 0.2; }
float seg_d(vec2 p, vec2 a, vec2 b) {
	vec2 ab = b - a;
	float t = clamp(dot(p - a, ab) / max(dot(ab, ab), 0.001), 0.0, 1.0);
	return length(p - (a + ab * t));
}

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = wp.xz;
	// grass: two scales of the CC0 map, normalised by its mean so the tint decides the colour
	vec3 ga = texture(grass_alb, p / 2.0).rgb * 0.6 + texture(grass_alb, p / 7.4 + 0.37).rgb * 0.4;
	ga /= grass_mean;
	float n1 = fbm(p / macro_m * 6.0);
	float n2 = fbm(p / (macro_m * 0.45));
	float n3 = fbm(p / (macro_m * 1.7));
	vec3 tint = mix(g1, g2, smoothstep(0.35, 0.65, n1));
	tint = mix(tint, g3, smoothstep(0.35, 0.65, n2) * 0.8);
	tint = mix(tint, g4, smoothstep(0.35, 0.65, n3) * 0.6);
	vec3 grass = ga * tint;
	float grough = texture(grass_rgh, p / 2.0).r;
	vec3 gn = texture(grass_nor, p / 2.0).rgb;
	// roads: distance to the nearest segment, ragged soft edge, grassy crown in the middle
	float d = 1e6;
	for (int i = 0; i < seg_count; i++) { d = min(d, seg_d(p, segs[i].xy, segs[i].zw)); }
	for (int i = 0; i < disc_count; i++) { d = min(d, max(length(p - discs[i].xy) - discs[i].z + half_w, 0.0)); }
	float dj = d + (fbm(p * 0.9) - 0.5) * 1.2;
	float mask = 1.0 - smoothstep(half_w - blend_w * 0.5, half_w + blend_w * 0.5, dj);
	mask *= 1.0 - 0.75 * (1.0 - smoothstep(0.15, 0.45, d)) * step(d, 0.45);     // grassy crown
	vec3 pa = texture(path_alb, p / 1.0).rgb / path_mean * path_col;
	ALBEDO = mix(grass, pa, mask);
	ROUGHNESS = mix(grough, texture(path_rgh, p).r, mask);
	vec3 nm = mix(gn, texture(path_nor, p).rgb, mask) * 2.0 - 1.0;
	nm.xy *= 0.8;
	vec3 nw = normalize(vec3(nm.x, nm.z, nm.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
}
