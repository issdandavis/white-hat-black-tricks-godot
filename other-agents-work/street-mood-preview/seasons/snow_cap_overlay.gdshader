// Harbor End snow caps (Graphy 2, original). Godot 4.7 Forward+. Used as a next_pass on kit materials
// (basalt boulders, moss, brick curb cap, roof shingles, porch / awning roofs, window trim, cherry bark,
// lawns): an opaque second pass, pushed out a few millimetres along the normal on up-facing faces, that
// keeps only the world-up-facing parts and discards the rest, so snow sits ON the surface (no z-fight)
// and still receives shadows / GI. Wind-drift noise breaks the edge. Realistic PBR, no toon.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform float snow_amount : hint_range(0.0, 1.0) = 0.7;
uniform vec4 snow_color : source_color = vec4(0.88, 0.9, 0.94, 1.0);
uniform float min_up : hint_range(0.0, 1.0) = 0.55;     // world normal.y where snow starts to hold
uniform float thickness_m = 0.018;
uniform float noise_scale = 1.6;
uniform float sparkle : hint_range(0.0, 1.0) = 0.35;

varying vec3 v_wn;
varying vec3 v_wp;

float hash12(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
float vnoise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash12(i), hash12(i + vec2(1.0, 0.0)), u.x), mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), u.x), u.y);
}
float fbm(vec2 p) { float a = 0.5; float s = 0.0; for (int i = 0; i < 4; i++) { s += a * vnoise(p); p = p * 2.03 + vec2(1.7, 9.2); a *= 0.5; } return s; }

void vertex() {
	v_wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float upf = smoothstep(min_up - 0.15, 1.0, v_wn.y);
	VERTEX += NORMAL * (0.004 + thickness_m * upf * snow_amount);
	v_wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float n = fbm(v_wp.xz * noise_scale + v_wp.y * 0.7) - 0.5;
	float n2 = vnoise(v_wp.xz * noise_scale * 7.0) - 0.5;
	float up = v_wn.y + n * 0.45 + n2 * 0.12;
	float cov = smoothstep(min_up, min_up + 0.18, up) * snow_amount * 1.25 + n * 0.5 - (1.0 - snow_amount) * 0.4;
	if (cov < 0.5) {
		discard;
	}
	float edge = smoothstep(0.5, 0.62, cov);
	vec3 c = snow_color.rgb * (0.93 + 0.07 * vnoise(v_wp.xz * 25.0));
	c = mix(c * 0.78, c, edge);                                     // thinner, greyer snow at the melt edge
	ALBEDO = c;
	ROUGHNESS = mix(0.5, 0.75, edge);
	float sp = smoothstep(0.93, 0.99, hash12(floor(v_wp.xz * 140.0) + floor(v_wp.y * 140.0)));
	SPECULAR = 0.45 + sp * sparkle;
	vec3 wn = normalize(v_wn + vec3(n2, 0.0, n) * 0.25);
	NORMAL = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz);
	BACKLIGHT = vec3(0.12, 0.14, 0.18) * edge;
}
