// harbor_water.gdshader — Graphy 2 World Graphics Kit (ours). PNW harbour / strait water for Forward+, GTX 1660 Ti class.
// Grey-green, gentle wind chop (two scrolling normal maps + one long swell), depth-faded colour and alpha, shore foam
// (depth-difference + noise breakup), fresnel sky reflection via the environment (no SSR / planar: cheap).
shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_back, diffuse_burley, specular_schlick_ggx;

uniform sampler2D depth_tex : hint_depth_texture, filter_linear_mipmap;
uniform sampler2D normal_a : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D normal_b : hint_normal, filter_linear_mipmap, repeat_enable;
uniform vec3 shallow_color : source_color = vec3(0.30, 0.40, 0.34);
uniform vec3 deep_color : source_color = vec3(0.07, 0.13, 0.12);
uniform vec3 foam_color : source_color = vec3(0.86, 0.88, 0.84);
uniform float absorb_depth = 7.0;          // metres to reach the deep colour
uniform float clear_depth = 1.6;           // metres of see-through edge
uniform float foam_depth = 1.1;            // metres of shore foam band
uniform vec2 wind = vec2(0.6, 0.35);       // m/s chop drift
uniform float chop_scale = 0.045;          // 1/m for normal_a (b is 2.3x)
uniform float chop_strength : hint_range(0.0, 2.0) = 0.55;
uniform float far_calm = 900.0;            // chop fades to a glassy sheen by this distance (reads as distance, kills aliasing)
uniform float swell_amp = 0.12;            // vertex swell (m)
uniform float roughness_v : hint_range(0.0, 1.0) = 0.06;

varying vec3 w_pos;
float hash12(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
float vnoise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash12(i), hash12(i + vec2(1, 0)), u.x), mix(hash12(i + vec2(0, 1)), hash12(i + vec2(1, 1)), u.x), u.y);
}
void vertex() {
	w_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float s = sin(dot(w_pos.xz, vec2(0.021, 0.013)) + TIME * 0.7) + 0.5 * sin(dot(w_pos.xz, vec2(-0.017, 0.031)) + TIME * 1.1);
	VERTEX.y += s * swell_amp;
	w_pos.y += s * swell_amp;
}
void fragment() {
	float dist = length(CAMERA_POSITION_WORLD - w_pos);
	float calm = clamp(1.0 - dist / far_calm, 0.0, 1.0);
	vec2 uva = w_pos.xz * chop_scale + wind * TIME * chop_scale;
	vec2 uvb = w_pos.xz * chop_scale * 2.3 - wind.yx * TIME * chop_scale * 1.7;
	vec3 na = texture(normal_a, uva).xyz * 2.0 - 1.0;
	vec3 nb = texture(normal_b, uvb).xyz * 2.0 - 1.0;
	vec2 nxy = (na.xy + nb.xy) * chop_strength * (0.25 + 0.75 * calm);
	NORMAL_MAP = normalize(vec3(nxy, 1.0)) * 0.5 + 0.5;
	NORMAL_MAP_DEPTH = 1.0;
	// scene depth under the surface
	float d_raw = texture(depth_tex, SCREEN_UV).r;
	vec4 ndc = vec4(SCREEN_UV * 2.0 - 1.0, d_raw, 1.0);
	vec4 vpos = INV_PROJECTION_MATRIX * ndc; vpos.xyz /= vpos.w;
	float thick = max(0.0, VERTEX.z - vpos.z);     // view-space distance through water
	float depth_m = thick * clamp(abs(dot(normalize(VERTEX), vec3(0.0, 0.0, -1.0))), 0.2, 1.0);
	float k = clamp(depth_m / absorb_depth, 0.0, 1.0);
	vec3 col = mix(shallow_color, deep_color, sqrt(k));
	// shore foam: thin broken band where the water meets the beach / seawall / pilings
	float fn = vnoise(w_pos.xz * 0.6 + vec2(TIME * 0.25, -TIME * 0.18)) * 0.6 + vnoise(w_pos.xz * 1.9 - TIME * 0.4) * 0.4;
	float band = 1.0 - smoothstep(0.0, foam_depth, depth_m);
	float foam = smoothstep(0.35, 0.75, band * (0.55 + fn * 0.9)) * calm;
	ALBEDO = mix(col, foam_color, foam);
	ROUGHNESS = mix(roughness_v, 0.75, foam);
	SPECULAR = 0.5;
	METALLIC = 0.0;
	ALPHA = mix(clamp(depth_m / clear_depth, 0.35, 1.0), 1.0, foam);
}
