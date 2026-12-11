// Harbor End sky (v6 art direction, original): gradient + sun/moon + big soft
// "storybook" cumulus (lit tops, shaded bellies, warm rims at golden hour),
// a thin warm haze band on the horizon, and stars at night.
// Heavy work runs only in the half-resolution pass.
shader_type sky;
// Compatibility has no half-resolution sky buffer. Shade the same sky in one pass.
#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
render_mode use_half_res_pass;
#endif

uniform vec3 top_color : source_color = vec3(0.25, 0.5, 0.85);
uniform vec3 horizon_color : source_color = vec3(0.7, 0.82, 0.92);
uniform vec3 ground_color : source_color = vec3(0.3, 0.32, 0.36);
uniform vec3 sun_tint : source_color = vec3(1.0, 0.95, 0.85);
uniform float night = 0.0;
uniform float warm = 0.0;              // 0 midday .. 1 golden hour / sunset (from ArtDirection moods)
uniform float cloud_cover = 0.52;
uniform float cloud_time = 0.0;
// looks pass: photographic cloud shapes from a CC0 Poly Haven HDRI (Kloofendal 48d Partly Cloudy, Greg Zaal /
// Jarod Guest), upper hemisphere, re-lit by the time-of-day colours below so dusk and night still work.
uniform sampler2D sky_photo : source_color, filter_linear, repeat_enable;
uniform float photo_amount = 0.0;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vnoise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float fbm(vec2 p) {
	float v = 0.0; float a = 0.5;
	for (int i = 0; i < 5; i++) { v += a * vnoise(p); p = p * 2.03 + vec2(1.7, 9.2); a *= 0.5; }
	return v;
}

void sky() {
#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
	if (!AT_HALF_RES_PASS && !AT_CUBEMAP_PASS) {
		vec3 c0 = HALF_RES_COLOR.rgb;
		if (LIGHT0_ENABLED) {
			float sd0 = max(dot(EYEDIR, LIGHT0_DIRECTION), 0.0);
			float disc0 = smoothstep(mix(0.9994, 0.99975, night), mix(0.9997, 0.9999, night), sd0);
			c0 = mix(c0, sun_tint * mix(6.0, 1.6, night), disc0 * HALF_RES_COLOR.a);
		}
		COLOR = c0;
	} else
#endif
	{
	vec3 d = EYEDIR;
	float h = d.y;
	vec3 col;
	if (h >= 0.0) {
		col = mix(horizon_color, top_color, pow(clamp(h, 0.0, 1.0), 0.5));
		// warm haze band hugging the horizon (painterly depth, stronger at golden hour)
		float band = exp(-h * 14.0);
		col = mix(col, mix(horizon_color, vec3(1.0, 0.86, 0.7), 0.35 + 0.4 * warm), band * (0.25 + 0.3 * warm) * (1.0 - night));
	} else {
		col = mix(horizon_color, ground_color, clamp(-h * 5.0, 0.0, 1.0));
	}
	vec3 sd = LIGHT0_DIRECTION;
	float sdot = max(dot(d, sd), 0.0);
	if (LIGHT0_ENABLED) {
		// wide soft halo + tighter glow around the sun (bigger + warmer when low)
		col += sun_tint * pow(sdot, mix(5.0, 60.0, night)) * mix(0.32 + 0.25 * warm, 0.08, night);
		col += sun_tint * pow(sdot, 48.0) * 0.35 * (1.0 - night);
		float disc = smoothstep(mix(0.9994, 0.99975, night), mix(0.9997, 0.9999, night), sdot);
		col = mix(col, sun_tint * mix(6.0, 1.6, night), disc);
	}
	float vis = 1.0;
	if (!AT_CUBEMAP_PASS && h > 0.0) {
		vec2 uv = d.xz / (h + 0.1);
		vec2 drift = vec2(cloud_time * 0.008, cloud_time * 0.003);
		float cov;
		float shade;
		if (photo_amount > 0.5) {
			vec2 puv = vec2(atan(d.x, -d.z) / 6.2831853 + 0.5 + cloud_time * 0.000015, acos(clamp(h, 0.0, 1.0)) / 1.5707963);
			vec3 pc = textureLod(sky_photo, puv, 0.0).rgb;
			float mx = max(pc.r, max(pc.g, pc.b));
			float sat = (mx - min(pc.r, min(pc.g, pc.b))) / max(mx, 0.001);
			float lum = dot(pc, vec3(0.2126, 0.7152, 0.0722));
			cov = (1.0 - smoothstep(0.16, 0.42, sat)) * smoothstep(0.03, 0.12, lum) * clamp(cloud_cover * 1.6, 0.0, 1.0);
			shade = clamp(lum * 1.6, 0.0, 1.0);
		} else {
			float c = fbm(uv * 0.55 + drift);
			// big cumulus shapes: sharpen the noise into puffs
			cov = smoothstep(1.0 - cloud_cover, 1.0 - cloud_cover + 0.12, c);
			// fake self-shadow: sample a little toward the sun; denser there = shaded belly
			vec2 to_sun = normalize(sd.xz + vec2(0.0001)) * 0.12;
			float c2 = fbm(uv * 0.55 + drift + to_sun);
			shade = clamp((c2 - c) * 4.0 + 0.55, 0.0, 1.0);
		}
		vec3 lit_col = mix(vec3(1.0, 0.99, 0.97), mix(vec3(1.0, 0.82, 0.62), sun_tint, 0.5), warm * 0.8);
		vec3 belly = mix(mix(top_color, vec3(0.62, 0.66, 0.78), 0.6), vec3(0.72, 0.5, 0.58), warm * 0.6);
		vec3 cloud_col = mix(belly, lit_col, shade);
		// silver lining toward the sun
		float edge = cov * (1.0 - cov) * 4.0;
		cloud_col += sun_tint * edge * pow(sdot, 3.0) * (0.35 + 0.5 * warm);
		cloud_col = mix(cloud_col, horizon_color * 0.5 + vec3(0.05, 0.05, 0.1), night);
		float a = cov * smoothstep(0.0, 0.16, h) * 0.92;
		col = mix(col, cloud_col, a);
		vis = 1.0 - a;
		if (night > 0.01) {
			vec2 sp = floor(d.xz / (h + 0.4) * 260.0);
			float s = step(0.9975, hash(sp)) * smoothstep(0.55, 0.95, night) * (1.0 - cov) * smoothstep(0.05, 0.3, h);
			col += vec3(s * 1.5);
		}
	}
	COLOR = col;
	ALPHA = vis;    // full-res pass hides the sun disc behind clouds
	}
}
