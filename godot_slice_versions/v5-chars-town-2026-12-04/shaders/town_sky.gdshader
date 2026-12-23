// Harbor End sky (v5): gradient + sun/moon + soft drifting clouds + stars.
// Original shader written for this project.
shader_type sky;
render_mode use_half_res_pass;

uniform vec3 top_color : source_color = vec3(0.25, 0.5, 0.85);
uniform vec3 horizon_color : source_color = vec3(0.7, 0.82, 0.92);
uniform vec3 ground_color : source_color = vec3(0.3, 0.32, 0.36);
uniform vec3 sun_tint : source_color = vec3(1.0, 0.95, 0.85);
uniform float night = 0.0;
uniform float cloud_cover = 0.45;
uniform float cloud_time = 0.0;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vnoise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float fbm(vec2 p) {
	float v = 0.0; float a = 0.5;
	for (int i = 0; i < 4; i++) { v += a * vnoise(p); p = p * 2.03 + vec2(1.7, 9.2); a *= 0.5; }
	return v;
}

void sky() {
	// heavy work (clouds/stars) only in the half-resolution pass; the full-res
	// pass just upsamples it and redraws the crisp sun disc
	if (!AT_HALF_RES_PASS && !AT_CUBEMAP_PASS) {
		vec3 c0 = HALF_RES_COLOR.rgb;
		if (LIGHT0_ENABLED) {
			float sd0 = max(dot(EYEDIR, LIGHT0_DIRECTION), 0.0);
			float disc0 = smoothstep(mix(0.9994, 0.99975, night), mix(0.9997, 0.9999, night), sd0);
			c0 = mix(c0, sun_tint * mix(6.0, 1.6, night), disc0);
		}
		COLOR = c0;
	} else {
	vec3 d = EYEDIR;
	float h = d.y;
	vec3 col;
	if (h >= 0.0) {
		col = mix(horizon_color, top_color, pow(clamp(h, 0.0, 1.0), 0.45));
	} else {
		col = mix(horizon_color, ground_color, clamp(-h * 5.0, 0.0, 1.0));
	}
	vec3 sd = LIGHT0_DIRECTION;
	float sdot = max(dot(d, sd), 0.0);
	if (LIGHT0_ENABLED) {
		// broad glow + crisp disc (sun by day, small pale moon at night)
		col += sun_tint * pow(sdot, mix(6.0, 60.0, night)) * mix(0.35, 0.08, night);
		float disc = smoothstep(mix(0.9994, 0.99975, night), mix(0.9997, 0.9999, night), sdot);
		col = mix(col, sun_tint * mix(6.0, 1.6, night), disc);
	}
	if (!AT_CUBEMAP_PASS && h > 0.0) {
		vec2 uv = d.xz / (h + 0.12);
		float c = fbm(uv * 1.3 + vec2(cloud_time * 0.01, cloud_time * 0.004));
		float cov = smoothstep(1.0 - cloud_cover, 1.0 - cloud_cover + 0.35, c);
		float lit = 0.75 + 0.35 * pow(sdot, 4.0);
		vec3 cloud_col = mix(vec3(1.0, 0.98, 0.95) * lit, horizon_color * 0.55 + vec3(0.06, 0.05, 0.1), night);
		col = mix(col, cloud_col, cov * smoothstep(0.0, 0.18, h) * 0.85);
		// stars, hidden behind clouds
		if (night > 0.01) {
			vec2 sp = floor(d.xz / (h + 0.4) * 260.0);
			float s = step(0.9975, hash(sp)) * night * (1.0 - cov) * smoothstep(0.05, 0.3, h);
			col += vec3(s * 1.5);
		}
	}
	COLOR = col;
	}
}
