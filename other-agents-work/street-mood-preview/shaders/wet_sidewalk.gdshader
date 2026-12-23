// Harbor End wet poured-concrete sidewalk (Graphy 2, original). Godot 4.7 Forward+.
// Slab joints every slab_len_m along local Z (optionally drawn procedurally), moss/grass tint creeping
// out of the joints, world-space puddles biased toward the drain (road) side, damp darker curb faces
// and worn slab edges. For kit slabs with real 12 mm gaps set procedural_joints = false.
// Seasons (Dec 2026): snow_amount = snow packed into joints, slab edges, the curb top and the drain side
// (the walking line stays trodden); frost_amount = pale frost on joints / edges; leaf_litter = autumn
// leaves drifting toward the drain side. Seasonal uniforms default to 0 = the original spring look.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

group_uniforms surface;
uniform vec4 concrete_color : source_color = vec4(0.58, 0.57, 0.54, 1.0);
uniform float slab_tone_variation : hint_range(0.0, 0.3) = 0.07;
uniform float grit_normal : hint_range(0.0, 3.0) = 0.7;
group_uniforms joints;
uniform bool procedural_joints = true;
uniform float slab_len_m = 1.5;
uniform float slab_width_m = 3.0;
uniform float joint_width_m = 0.014;
uniform vec4 moss_tint : source_color = vec4(0.25, 0.33, 0.12, 1.0);
uniform float moss_amount : hint_range(0.0, 1.0) = 0.75;
uniform float edge_wear : hint_range(0.0, 1.0) = 0.5;
group_uniforms wet;
uniform float wetness : hint_range(0.0, 1.0) = 0.85;
uniform float wet_darken : hint_range(0.0, 1.0) = 0.38;
uniform float rough_dry : hint_range(0.0, 1.0) = 0.82;
uniform float rough_damp : hint_range(0.0, 1.0) = 0.36;
uniform float rough_puddle : hint_range(0.0, 1.0) = 0.05;
uniform float puddle_scale_m = 3.2;
uniform float puddle_coverage : hint_range(0.0, 1.0) = 0.24;
uniform float drain_side_x = 0.0;     // local X of the road-side (gutter) edge; puddles pool toward it
uniform float curb_damp : hint_range(0.0, 1.0) = 0.6;
group_uniforms season;
uniform float snow_amount : hint_range(0.0, 1.0) = 0.0;
uniform vec4 snow_color : source_color = vec4(0.85, 0.88, 0.92, 1.0);
uniform float frost_amount : hint_range(0.0, 1.0) = 0.0;
uniform float leaf_litter : hint_range(0.0, 1.0) = 0.0;
uniform vec4 leaf_a : source_color = vec4(0.78, 0.48, 0.10, 1.0);
uniform vec4 leaf_b : source_color = vec4(0.58, 0.18, 0.07, 1.0);
uniform vec4 leaf_c : source_color = vec4(0.72, 0.30, 0.07, 1.0);
group_uniforms;

varying vec3 wpos;
varying vec3 wnrm;
varying vec3 lpos;

float hash12(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
float vnoise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash12(i), hash12(i + vec2(1.0, 0.0)), u.x), mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), u.x), u.y);
}
float fbm(vec2 p) { float a = 0.5; float s = 0.0; for (int i = 0; i < 5; i++) { s += a * vnoise(p); p = p * 2.03 + vec2(1.7, 9.2); a *= 0.5; } return s; }
vec2 vgrad(vec2 q) { float e = 0.35; return vec2(vnoise(q + vec2(e, 0.0)) - vnoise(q - vec2(e, 0.0)), vnoise(q + vec2(0.0, e)) - vnoise(q - vec2(0.0, e))); }


// Seasonal leaf litter (Graphy 2): procedural fallen leaves, two offset 0.3 m cell grids, one leaf
// per occupied cell (kept inside its cell, so no neighbour search). Returns rgb + coverage.
vec4 leaf_litter_at(vec2 xz, float density, vec3 c0, vec3 c1, vec3 c2) {
	vec4 acc = vec4(0.0);
	for (int k = 0; k < 2; k++) {
		vec2 g = xz / 0.3 + float(k) * vec2(0.5, 0.37);
		vec2 cell = floor(g);
		vec2 f = fract(g);
		vec2 cid = cell + float(k) * 17.13;
		if (hash12(cid) < density) {
			vec2 c = vec2(hash12(cid + 3.1), hash12(cid + 7.7)) * 0.4 + 0.3;
			float ang = hash12(cid + 11.3) * 6.2832;
			vec2 q = f - c;
			q = vec2(q.x * cos(ang) - q.y * sin(ang), q.x * sin(ang) + q.y * cos(ang));
			float sz = 0.15 + 0.09 * hash12(cid + 5.5);
			q /= sz;
			float w = 0.48 * pow(max(1.0 - q.x * q.x, 0.0), 0.85) * (1.0 + 0.25 * q.x);
			float m = (1.0 - smoothstep(w - 0.1, w + 0.02, abs(q.y))) * (1.0 - smoothstep(0.96, 1.0, abs(q.x)));
			float stem = (1.0 - smoothstep(0.02, 0.05, abs(q.y))) * step(1.0, q.x) * (1.0 - smoothstep(1.0, 1.25, q.x));
			m = max(m, stem);
			float pick = hash12(cid + 2.9);
			vec3 col = pick < 0.4 ? c0 : (pick < 0.75 ? c1 : c2);
			col *= 0.8 + 0.35 * hash12(cid + 9.1);
			col *= 1.0 - 0.3 * (1.0 - smoothstep(0.015, 0.05, abs(q.y)));   // midrib
			acc = mix(acc, vec4(col, 1.0), m);
		}
	}
	return acc;
}

void vertex() {
	lpos = VERTEX;
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec2 xz = wpos.xz;
	float up = clamp(wnrm.y, 0.0, 1.0);
	float zf = lpos.z / slab_len_m;
	float jz = abs(fract(zf + 0.5) - 0.5) * slab_len_m;              // metres to nearest transverse joint
	float xf = (lpos.x - drain_side_x) / slab_width_m;
	float jx = abs(fract(xf + 0.5) - 0.5) * slab_width_m;           // metres to nearest long edge
	float jd = min(jz, jx);
	float slab_id = hash12(vec2(floor(zf), floor(xf)) + 3.7);
	vec3 base = concrete_color.rgb * (1.0 + (slab_id - 0.5) * 2.0 * slab_tone_variation);
	float grit = vnoise(xz * 40.0) * 0.6 + vnoise(xz * 97.0) * 0.4;
	float fade = 1.0 - smoothstep(0.01, 0.05, length(fwidth(xz)));
	base *= mix(1.0, 0.86 + 0.26 * grit, fade);
	base *= 0.9 + 0.2 * fbm(xz / 2.5);
	// moss creeping out of joints
	float mn = fbm(xz * 1.7 + 4.0);
	float moss = (1.0 - smoothstep(0.0, 0.05 + 0.07 * mn, jd)) * smoothstep(0.38, 0.6, mn) * moss_amount * up;
	// worn slab edges (slightly lighter, rougher) and dark joint lines
	float edge = (1.0 - smoothstep(0.0, 0.05, jd)) * edge_wear * up;
	float joint = procedural_joints ? (1.0 - smoothstep(joint_width_m * 0.5, joint_width_m * 0.5 + max(fwidth(jd), 0.002), jd)) : 0.0;
	// wetness + puddles pooled toward the road edge
	float wet = wetness * (0.7 + 0.3 * smoothstep(0.3, 0.6, fbm(xz / 8.0 + 11.0)));
	float drain = 1.0 - smoothstep(0.0, 1.2, abs(lpos.x - drain_side_x));
	float pn = fbm(xz / puddle_scale_m + 2.1) + drain * 0.12 - (1.0 - wetness) * 0.5;
	float thr = 0.66 - puddle_coverage * 0.4;
	float pud = smoothstep(thr - 0.012, thr + 0.03, pn) * up;
	// vertical curb faces: damp, darker toward the gutter
	float vert = 1.0 - smoothstep(0.3, 0.7, up);
	float curb = vert * curb_damp * (0.55 + 0.45 * (1.0 - smoothstep(-0.05, 0.15, lpos.y)));
	float vgrit = vnoise(vec2(lpos.x + lpos.z, lpos.y) * 30.0) * 0.6 + vnoise(vec2(lpos.x + lpos.z, lpos.y) * 4.0) * 0.4;
	vec3 alb = base;
	alb = mix(alb, alb * 1.08, edge);
	alb = mix(alb, moss_tint.rgb * (0.7 + 0.6 * mn), moss);
	alb *= 1.0 - joint * 0.75;
	alb *= mix(1.0, 1.0 - wet_darken, wet);
	alb *= 1.0 - curb * (0.6 + 0.3 * vgrit);
	alb *= mix(1.0, 0.8 + 0.35 * vgrit, vert);
	alb *= mix(1.0, 0.78, pud);
	float rough = mix(rough_dry, rough_damp, wet);
	rough = mix(rough, 0.7, moss);
	rough = mix(rough, rough + 0.12, edge);
	rough = mix(rough, 0.5, curb);
	rough = mix(rough, rough_puddle, pud);
	// --- seasons ---
	float lf = 0.0;
	if (leaf_litter > 0.001) {
		float lden = leaf_litter * (0.25 + 0.75 * (1.0 - smoothstep(0.0, 1.8, abs(lpos.x - drain_side_x)))) * smoothstep(0.3, 0.62, fbm(xz / 2.5 + 8.0) + 0.12) * up;
		vec4 L = leaf_litter_at(xz, lden, leaf_a.rgb, leaf_b.rgb, leaf_c.rgb);
		lf = L.a;
		alb = mix(alb, L.rgb * mix(1.0, 0.72, wet), lf);
		rough = mix(rough, mix(0.75, 0.32, wet), lf);
	}
	float snow = 0.0;
	if (snow_amount > 0.001 || frost_amount > 0.001) {
		float jn = 1.0 - smoothstep(0.0, 0.05 + 0.1 * fbm(xz * 3.0), jd);                 // joints and slab edges
		float drain_s = 1.0 - smoothstep(0.1, 0.55 + 0.5 * fbm(xz * 1.3 + 5.0), abs(lpos.x - drain_side_x));
		float patchy = smoothstep(0.6, 0.76, fbm(xz / 1.3 + 17.0) + drain_s * 0.25);
		float top_edge = vert * (1.0 - smoothstep(0.0, 0.05, abs(lpos.y - 0.12)));       // curb lip
		float sn = clamp(max(max(jn * 0.85, drain_s), patchy) * up + top_edge * 0.6, 0.0, 1.0) * snow_amount * 1.3;
		snow = smoothstep(0.35, 0.8, sn);
		float fr = frost_amount * up * max(jn, 0.35 * smoothstep(0.4, 0.8, vnoise(xz * 11.0)));
		alb = mix(alb, snow_color.rgb * 0.82, fr * 0.5 * (1.0 - snow));
		alb = mix(alb, snow_color.rgb * (0.9 + 0.1 * vnoise(xz * 13.0)), snow);
		rough = mix(rough, 0.6, max(snow, fr * 0.4));
		pud *= 1.0 - snow;
	}
	vec2 g = vgrad(xz * 40.0) * 0.6 + vgrad(xz * 9.0) * 0.4;
	vec3 nw = normalize(wnrm + vec3(-g.x, 0.0, -g.y) * grit_normal * fade * (1.0 - pud) * up * (1.0 - 0.7 * snow));
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	ALBEDO = alb;
	ROUGHNESS = clamp(rough, 0.03, 1.0);
	SPECULAR = mix(0.5, 0.6, pud);
	CLEARCOAT = 0.45 * wet * (1.0 - pud) * (1.0 - moss) * (1.0 - snow) * (1.0 - lf * 0.5);
	CLEARCOAT_ROUGHNESS = 0.2;
}
