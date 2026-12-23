// Harbor End wet asphalt (Graphy 2, original). Godot 4.7 Forward+.
// Procedural rain-cleared PNW road: aggregate micro-normal, world-space puddles (mirror-smooth),
// damp clear-coat sheen, darker wet albedo, polished tire tracks, worn double-yellow + white edge lines.
// Lane markings use UV.x across the road (0..1 = road_width_m), so any road strip with across-UVs works.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

group_uniforms surface;
uniform vec4 asphalt_dry : source_color = vec4(0.30, 0.30, 0.31, 1.0);
uniform vec4 asphalt_patch : source_color = vec4(0.21, 0.21, 0.22, 1.0);
uniform float aggregate_scale_m = 0.03;
uniform float aggregate_normal : hint_range(0.0, 3.0) = 1.1;
group_uniforms wet;
uniform float wetness : hint_range(0.0, 1.0) = 0.9;
uniform float wet_darken : hint_range(0.0, 1.0) = 0.42;
uniform float rough_dry : hint_range(0.0, 1.0) = 0.88;
uniform float rough_damp : hint_range(0.0, 1.0) = 0.42;
uniform float rough_puddle : hint_range(0.0, 1.0) = 0.06;
uniform float puddle_scale_m = 6.5;
uniform float puddle_coverage : hint_range(0.0, 1.0) = 0.36;
uniform float clearcoat_amount : hint_range(0.0, 1.0) = 0.65;
uniform float tire_track_sheen : hint_range(0.0, 1.0) = 0.7;
group_uniforms markings;
uniform float road_width_m = 10.0;
uniform float center_line_u : hint_range(0.0, 1.0) = 0.5;
uniform float line_width_m = 0.11;
uniform float edge_line_from_side_m = 0.55;
uniform vec4 yellow_paint : source_color = vec4(0.86, 0.64, 0.14, 1.0);
uniform vec4 white_paint : source_color = vec4(0.86, 0.86, 0.83, 1.0);
group_uniforms;

varying vec3 wpos;
varying vec3 wnrm;

float hash12(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
float vnoise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash12(i), hash12(i + vec2(1.0, 0.0)), u.x), mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), u.x), u.y);
}
float fbm(vec2 p) { float a = 0.5; float s = 0.0; for (int i = 0; i < 5; i++) { s += a * vnoise(p); p = p * 2.03 + vec2(1.7, 9.2); a *= 0.5; } return s; }
vec2 vgrad(vec2 q) { float e = 0.35; return vec2(vnoise(q + vec2(e, 0.0)) - vnoise(q - vec2(e, 0.0)), vnoise(q + vec2(0.0, e)) - vnoise(q - vec2(0.0, e))); }

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

float line_mask(float d, float c, float w, float aa) { return 1.0 - smoothstep(w * 0.5 - aa, w * 0.5 + aa, abs(d - c)); }

void fragment() {
	vec2 xz = wpos.xz;
	float W = road_width_m;
	float d = UV.x * W;
	float aa = max(fwidth(d), 0.003);
	// tone: sealed patches + aggregate speckle
	float macro = fbm(xz / 9.0);
	vec3 base = mix(asphalt_dry.rgb, asphalt_patch.rgb, smoothstep(0.48, 0.6, macro));
	float sp1 = vnoise(xz / aggregate_scale_m);
	float sp2 = vnoise(xz / (aggregate_scale_m * 0.43) + 13.0);
	float fade = 1.0 - smoothstep(0.35, 1.6, length(fwidth(xz)) / aggregate_scale_m);
	base *= mix(1.0, 0.8 + 0.42 * sp1 * sp2 + 0.08 * sp1, fade);
	// markings: double yellow centre + white edge lines, worn
	float c = center_line_u * W;
	float yl = max(line_mask(d, c - 0.09, line_width_m, aa), line_mask(d, c + 0.09, line_width_m, aa));
	float wl = max(line_mask(d, edge_line_from_side_m, line_width_m * 1.2, aa), line_mask(d, W - edge_line_from_side_m, line_width_m * 1.2, aa));
	float wear = smoothstep(0.22, 0.5, vnoise(xz * 2.7) * 0.6 + vnoise(xz * 13.0) * 0.4);
	yl *= wear; wl *= wear;
	float paint = max(yl, wl);
	// polished tire tracks (two per lane)
	float tr = 0.0;
	float l1 = c * 0.5; float l2 = c + (W - c) * 0.5;
	tr = max(tr, exp(-pow((d - (l1 - 0.85)) / 0.42, 2.0)));
	tr = max(tr, exp(-pow((d - (l1 + 0.85)) / 0.42, 2.0)));
	tr = max(tr, exp(-pow((d - (l2 - 0.85)) / 0.42, 2.0)));
	tr = max(tr, exp(-pow((d - (l2 + 0.85)) / 0.42, 2.0)));
	// wetness with drying patches, puddles pooled toward gutters
	float dryp = fbm(xz / 14.0 + 31.0);
	float wet = wetness * (0.72 + 0.28 * smoothstep(0.32, 0.62, dryp));
	float gutter = 1.0 - smoothstep(0.0, 1.5, min(d, W - d));
	float pn = fbm(xz / puddle_scale_m + 5.3) + gutter * 0.2 + tr * 0.05 - (1.0 - wetness) * 0.5;
	float thr = 0.68 - puddle_coverage * 0.4;
	float pud = smoothstep(thr - 0.012, thr + 0.03, pn);
	float ring = smoothstep(thr - 0.07, thr - 0.005, pn) * (1.0 - pud);
	vec3 alb = base;
	alb = mix(alb, yellow_paint.rgb, yl);
	alb = mix(alb, white_paint.rgb, wl);
	alb *= mix(1.0, 1.0 - wet_darken * mix(1.0, 0.4, paint), wet);
	alb *= 1.0 - 0.1 * tr * wet;
	alb *= mix(1.0, 0.85, ring);
	alb *= mix(1.0, 0.82, pud);
	float rough = mix(rough_dry, rough_damp, wet);
	rough = mix(rough, 0.32, paint * wet);
	rough = mix(rough, 0.2, tr * tire_track_sheen * wet);
	rough = mix(rough, rough * 0.7, ring);
	rough = mix(rough, rough_puddle, pud);
	// aggregate micro-normal (flattened by water + tire polish + paint)
	vec2 g = vgrad(xz / aggregate_scale_m) * 0.6 + vgrad(xz / (aggregate_scale_m * 0.43) + 13.0) * 0.4;
	float ns = aggregate_normal * fade * (1.0 - pud) * (1.0 - 0.6 * tr) * (1.0 - 0.7 * paint);
	vec3 nw = normalize(wnrm + vec3(-g.x, 0.0, -g.y) * ns);
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	ALBEDO = alb;
	ROUGHNESS = rough;
	METALLIC = 0.0;
	SPECULAR = mix(0.5, 0.62, pud);
	CLEARCOAT = clearcoat_amount * wet * (1.0 - pud);
	CLEARCOAT_ROUGHNESS = 0.16;
}
