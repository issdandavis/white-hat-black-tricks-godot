// terrain_splat.gdshader — Graphy 2 World Graphics Kit (ours, project). Godot 4.7 Forward+ / Mobile.
// PBR splat for the compressed Issaquah valley. Layers (Texture2DArray slice order):
//   0 asphalt (road)  1 gravel (town pad)  2 packed trail dirt  3 PNW forest duff  4 mossy rock  5 wetland mud
// Weights come from: masks (R road, G town pad, B trail, A wetland), moisture (L), world slope and height.
// Height-aware blending (texture luminance as height), 2-scale + macro-noise break-up of tiling,
// triplanar mossy rock on steep faces, far-distance forest-canopy tint so the valley reads wooded past the
// foliage cull distance. Mesh UV0 = world-normalised (pixel-centre) coords matching the mask PNGs.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform sampler2DArray layer_albedo_rough : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray layer_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D masks : filter_linear, repeat_disable;     // R road, G pad, B trail distance / 16 m, A wetland
uniform sampler2D moisture : filter_linear, repeat_disable;  // L = flow x north-facing wetness
// metres per texture repeat, per layer
uniform float tile_asphalt = 5.0;
uniform float tile_gravel = 4.0;
uniform float tile_trail = 3.0;
uniform float tile_duff = 4.0;
uniform float tile_rock = 6.0;
uniform float tile_mud = 3.5;
uniform float trail_half_width = 0.8;
uniform vec3 trail_tint = vec3(1.35, 1.25, 1.08);  // packed, sun-bleached tread  // metres (tread ~1.6 m)
uniform float duff_desaturate : hint_range(0.0, 1.0) = 0.3;
uniform float normal_strength : hint_range(0.0, 2.0) = 1.0;
uniform float rock_slope_lo : hint_range(0.0, 1.0) = 0.16;   // 1 - n.y  (0.16 ~ 33 deg)
uniform float rock_slope_hi : hint_range(0.0, 1.0) = 0.30;   // (0.30 ~ 46 deg)
uniform float moss_height_lo = 60.0;   // above this, rock gets a little less mossy / greyer
uniform float wet_darken : hint_range(0.0, 1.0) = 0.35;
uniform float macro_strength : hint_range(0.0, 0.5) = 0.16;
uniform float far_blend_start = 30.0;   // start mixing the large-scale sample
uniform float far_blend_end = 140.0;
uniform vec3 canopy_color : source_color = vec3(0.065, 0.085, 0.05);
uniform vec3 canopy_color_b : source_color = vec3(0.10, 0.12, 0.065);
uniform float canopy_start = 150.0;     // foliage MultiMesh cull is 220 m; tint takes over before it
uniform float canopy_end = 300.0;
uniform float canopy_amount : hint_range(0.0, 1.0) = 0.92;
uniform vec3 pad_tint : source_color = vec3(0.62, 0.6, 0.57);   // darker, dirtier town gravel
uniform float puddle_amount : hint_range(0.0, 1.0) = 0.0;  // set by world_lighting (rain/night wet look)
// ---- districts (optional, set by DistrictZoneManager; off = identical to the pre-district kit) ----
// RGBA weights over the heightmap extent: R industrial gravel/asphalt wear, G campus lawn, B wetland mud, A ridge granite/heather
uniform bool use_district_ground = false;
uniform sampler2D district_ground : filter_linear, repeat_disable;
uniform vec3 lawn_color : source_color = vec3(0.30, 0.40, 0.17);
uniform vec3 heather_color : source_color = vec3(0.36, 0.33, 0.35);
uniform vec3 worn_gravel_tint : source_color = vec3(0.70, 0.69, 0.66);

varying vec3 w_pos;
varying vec3 w_nrm;

float hash12(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
float vnoise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash12(i), hash12(i + vec2(1, 0)), u.x), mix(hash12(i + vec2(0, 1)), hash12(i + vec2(1, 1)), u.x), u.y);
}
float fbm(vec2 p) { float a = 0.5, s = 0.0; for (int i = 0; i < 4; i++) { s += a * vnoise(p); p = p * 2.03 + 17.1; a *= 0.5; } return s; }

// sample one layer on the XZ plane with near/far scales; returns albedo.rgb, rough in .a; normal (tangent) in n
vec4 sample_xz(float layer, float tile, vec2 xz, float far_t, out vec3 n) {
	vec2 uv1 = xz / tile;
	vec4 a = texture(layer_albedo_rough, vec3(uv1, layer));
	vec3 nn = texture(layer_normal, vec3(uv1, layer)).rgb * 2.0 - 1.0;
	if (far_t > 0.001) {
		// rotated, 3.7x larger second sample hides the repeat at distance
		vec2 uv2 = mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)) * xz / (tile * 3.7);
		vec4 a2 = texture(layer_albedo_rough, vec3(uv2, layer));
		vec3 n2 = texture(layer_normal, vec3(uv2, layer)).rgb * 2.0 - 1.0;
		a = mix(a, a2, far_t * 0.6);
		nn = normalize(mix(nn, n2, far_t * 0.6));
	}
	n = nn; return a;
}
// world-space normal from an OpenGL tangent normal projected on XZ (T=+x, image-up = -z)
vec3 xz_to_world(vec3 tn, vec3 wn) { return normalize(wn * tn.z + vec3(tn.x, 0.0, -tn.y) * normal_strength); }

vec4 sample_rock_triplanar(vec3 p, vec3 wn, float far_t, out vec3 nw) {
	vec3 bw = pow(abs(wn), vec3(4.0)); bw /= (bw.x + bw.y + bw.z);
	vec3 nx, ny, nz;
	vec4 ax = sample_xz(4.0, tile_rock, p.zy * vec2(1.0, -1.0), far_t, nx);
	vec4 ay = sample_xz(4.0, tile_rock, p.xz, far_t, ny);
	vec4 az = sample_xz(4.0, tile_rock, p.xy * vec2(1.0, -1.0), far_t, nz);
	// whiteout-style reorientation per plane
	// X plane: u -> +z, image-up -> +y ; Z plane: u -> +x, image-up -> +y
	vec3 n_x = normalize(vec3(sign(wn.x) * nx.z, nx.y * normal_strength, nx.x * normal_strength));
	vec3 n_y = xz_to_world(ny, vec3(0, 1, 0));
	vec3 n_z = normalize(vec3(nz.x * normal_strength, nz.y * normal_strength, sign(wn.z) * nz.z));
	nw = normalize(n_x * bw.x + n_y * bw.y + n_z * bw.z + wn * 0.5);
	return ax * bw.x + ay * bw.y + az * bw.z;
}

// height-aware blend: lets gravel poke through mud, moss sit in rock cracks, etc.
float hblend(float base_h, float top_h, float w) {
	float t = clamp(w * 1.6 - 0.3 + (top_h - base_h) * 0.6, 0.0, 1.0);
	return smoothstep(0.0, 1.0, mix(t, w, 0.35));
}
float lum(vec3 c) { return dot(c, vec3(0.299, 0.587, 0.114)); }

void vertex() {
	w_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	w_nrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 wn = normalize(w_nrm);
	float dist = length(w_pos - CAMERA_POSITION_WORLD);
	float far_t = smoothstep(far_blend_start, far_blend_end, dist);
	vec4 m = texture(masks, UV);
	float moist = texture(moisture, UV).r;
	float slope = 1.0 - wn.y;
	float macro = fbm(w_pos.xz * 0.012);
	float micro = vnoise(w_pos.xz * 0.21);

	// ---- weights ----
	float road = m.r;
	float pad = m.g * (1.0 - road);
	float trail_d = m.b * 16.0 + (micro - 0.5) * 0.45;                 // metres from the trail centreline
	float trail = 1.0 - smoothstep(trail_half_width, trail_half_width + 0.5, trail_d);
	trail = max(trail, (1.0 - smoothstep(trail_half_width + 0.3, trail_half_width + 1.6, trail_d)) * 0.5 * step(0.45, micro));   // scuffed edges
	float wet = max(m.a, smoothstep(0.62, 0.9, moist + (macro - 0.5) * 0.2) * (1.0 - smoothstep(0.05, 0.14, slope)));
	vec4 dg = use_district_ground ? texture(district_ground, UV) : vec4(0.0);
	wet = max(wet, dg.b * smoothstep(0.35, 0.75, macro + moist * 0.6) * (1.0 - smoothstep(0.08, 0.2, slope)));
	float rock = smoothstep(rock_slope_lo, rock_slope_hi, slope + (macro - 0.5) * 0.12);
	rock = max(rock, dg.a * smoothstep(0.5, 0.72, macro + slope * 0.8) * 0.85);
	rock *= (1.0 - road) * (1.0 - pad * 0.8);

	// ---- layers ----
	vec3 n_duff, n_mud, n_trail, n_grav, n_asph, n_rock_w;
	vec4 duff = sample_xz(3.0, tile_duff, w_pos.xz, far_t, n_duff);
	vec4 col = duff; vec3 nw = xz_to_world(n_duff, wn); float h = lum(duff.rgb);
	// a touch of greener duff where it's moist, browner on dry south faces
	col.rgb = mix(col.rgb, vec3(lum(col.rgb)), duff_desaturate);
	col.rgb *= mix(vec3(1.0, 0.97, 0.88), vec3(0.82, 0.98, 0.76), clamp(moist * 1.3, 0.0, 1.0));   // mossier where wet
	if (wet > 0.01) {
		vec4 mud = sample_xz(5.0, tile_mud, w_pos.xz, far_t, n_mud);
		float t = hblend(h, lum(mud.rgb), wet);
		col = mix(col, mud, t); nw = normalize(mix(nw, xz_to_world(n_mud, wn), t)); h = mix(h, lum(mud.rgb), t);
	}
	if (rock > 0.01) {
		vec4 rk = sample_rock_triplanar(w_pos, wn, far_t, n_rock_w);
		rk.rgb = mix(rk.rgb, rk.rgb * vec3(1.06, 1.04, 1.02) + 0.02, smoothstep(moss_height_lo, moss_height_lo + 60.0, w_pos.y));
		float t = hblend(h, lum(rk.rgb) + 0.15, rock);
		col = mix(col, rk, t); nw = normalize(mix(nw, n_rock_w, t)); h = mix(h, lum(rk.rgb), t);
	}
	// district ground identity (under trail/pad/road so those stay crisp)
	if (dg.g > 0.01) {   // campus: mown lawn, a touch of warm sun-bleach in the macro noise
		float lawn = dg.g * (1.0 - rock) * (1.0 - wet * 0.7);
		vec3 lc = lawn_color * (0.75 + 0.5 * lum(col.rgb) / 0.25) * (0.9 + 0.2 * macro) * mix(vec3(1.0), vec3(1.08, 1.02, 0.86), smoothstep(0.55, 0.8, micro));
		col.rgb = mix(col.rgb, lc, lawn * 0.85); col.a = mix(col.a, 0.82, lawn);
	}
	if (dg.r > 0.01) {   // industrial: compacted gravel yards with darker worn-asphalt patches
		vec3 n_ig; vec4 ig = sample_xz(1.0, tile_gravel, w_pos.xz, far_t, n_ig);
		ig.rgb *= worn_gravel_tint * (0.8 + 0.35 * macro);
		float t = hblend(h, lum(ig.rgb), dg.r * (1.0 - rock) * smoothstep(0.25, 0.55, macro + 0.2));
		col = mix(col, ig, t); nw = normalize(mix(nw, xz_to_world(n_ig, wn), t)); h = mix(h, lum(ig.rgb), t);
		vec3 n_wa; vec4 wa = sample_xz(0.0, tile_asphalt, w_pos.xz, far_t, n_wa);
		float ta = dg.r * smoothstep(0.62, 0.7, fbm(w_pos.xz * 0.035 + 3.1)) * (1.0 - rock);
		col = mix(col, wa * vec4(vec3(0.85), 1.0), ta); nw = normalize(mix(nw, xz_to_world(n_wa, wn), ta));
	}
	if (dg.a > 0.01) {   // ridge: heather tint on the open ground between granite
		float ht = dg.a * (1.0 - rock) * smoothstep(0.35, 0.65, micro * 0.5 + macro);
		col.rgb = mix(col.rgb, heather_color * (0.7 + 0.6 * lum(col.rgb) / 0.25), ht * 0.35);
	}
	if (trail > 0.01) {
		vec4 tr = sample_xz(2.0, tile_trail, w_pos.xz, far_t, n_trail);
		tr.rgb *= trail_tint;
		float t = hblend(h, lum(tr.rgb), trail);
		col = mix(col, tr, t); nw = normalize(mix(nw, xz_to_world(n_trail, wn), t)); h = mix(h, lum(tr.rgb), t);
	}
	if (pad > 0.01) {
		vec4 gr = sample_xz(1.0, tile_gravel, w_pos.xz, far_t, n_grav);
		gr.rgb *= pad_tint * (0.85 + 0.3 * macro);
		float t = hblend(h, lum(gr.rgb), pad);
		col = mix(col, gr, t); nw = normalize(mix(nw, xz_to_world(n_grav, wn), t));
	}
	if (road > 0.01) {
		vec4 as = sample_xz(0.0, tile_asphalt, w_pos.xz, 0.0, n_asph);
		float t = smoothstep(0.25, 0.75, road + (micro - 0.5) * 0.3);
		col = mix(col, as, t); nw = normalize(mix(nw, xz_to_world(n_asph, wn), t));
	}

	// ---- wetness: darker, glossier albedo near water / in puddles ----
	float wet_look = clamp(wet * 0.8 + moist * 0.2 + puddle_amount * clamp(1.0 - slope * 4.0, 0.0, 1.0) * (0.3 + 0.7 * step(0.6, micro)), 0.0, 1.0);
	wet_look *= 1.0 - rock * 0.6;
	col.rgb *= 1.0 - wet_darken * wet_look;
	col.a = mix(col.a, 0.38, wet_look * 0.6);

	// ---- macro break-up of tiling ----
	col.rgb *= 1.0 + (macro - 0.5) * 2.0 * macro_strength;

	// ---- far forest canopy tint (trees are culled past ~220 m; the ground should still read as woods) ----
	float forest = (1.0 - road) * (1.0 - pad) * (1.0 - trail) * (1.0 - wet) * (1.0 - rock * 0.75) * (1.0 - clamp(dg.r + dg.g, 0.0, 1.0) * 0.85);
	float ct = smoothstep(canopy_start, canopy_end, dist) * forest * canopy_amount;
	vec3 canopy = mix(canopy_color, canopy_color_b, fbm(w_pos.xz * 0.05)) * (0.8 + 0.4 * vnoise(w_pos.xz * 0.3));
	col.rgb = mix(col.rgb, canopy, ct);
	col.a = mix(col.a, 0.9, ct);
	nw = normalize(mix(nw, wn, ct * 0.7));

	ALBEDO = col.rgb;
	ROUGHNESS = clamp(col.a, 0.04, 1.0);
	METALLIC = 0.0;
	SPECULAR = 0.4;
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
}
