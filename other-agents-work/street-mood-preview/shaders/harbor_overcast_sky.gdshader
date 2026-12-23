// Harbor End rain-cleared overcast sky (Graphy 2, original). Godot 4.7 sky shader.
// Cool silver-blue overcast with a soft bright cloud break around the low sun, silver-lit cloud edges,
// pale misty horizon. Static (no TIME) so the radiance cubemap is computed once.
shader_type sky;

uniform vec4 zenith_color : source_color = vec4(0.30, 0.43, 0.62, 1.0);
uniform vec4 horizon_color : source_color = vec4(0.80, 0.83, 0.86, 1.0);
uniform vec4 cloud_lit : source_color = vec4(0.94, 0.95, 0.97, 1.0);
uniform vec4 cloud_shade : source_color = vec4(0.36, 0.40, 0.48, 1.0);
uniform vec4 ground_color : source_color = vec4(0.25, 0.27, 0.28, 1.0);
uniform vec4 sun_tint : source_color = vec4(1.0, 0.93, 0.82, 1.0);
uniform float cloud_coverage : hint_range(0.0, 1.0) = 0.52;
uniform float cloud_scale = 1.4;
uniform float break_strength : hint_range(0.0, 1.0) = 0.55;
uniform float sun_glow : hint_range(0.0, 4.0) = 0.9;
uniform float sky_energy = 1.0;
// Seasons (Dec 2026). Defaults reproduce the original spring sky.
uniform float cloud_softness : hint_range(0.2, 2.0) = 1.0;      // < 1 = crisper fair-weather cumulus edges
uniform float cloud_brightness = 1.0;
uniform vec4 haze_color : source_color = vec4(0.80, 0.83, 0.86, 1.0);
uniform float haze_amount : hint_range(0.0, 1.0) = 0.0;          // warm/cool band low on the horizon
uniform float sun_disk = 6.0;

float hash12(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
float vnoise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash12(i), hash12(i + vec2(1.0, 0.0)), u.x), mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), u.x), u.y);
}
float fbm(vec2 p) { float a = 0.5; float s = 0.0; for (int i = 0; i < 5; i++) { s += a * vnoise(p); p = p * 2.03 + vec2(1.7, 9.2); a *= 0.5; } return s; }
vec2 vgrad(vec2 q) { float e = 0.35; return vec2(vnoise(q + vec2(e, 0.0)) - vnoise(q - vec2(e, 0.0)), vnoise(q + vec2(0.0, e)) - vnoise(q - vec2(0.0, e))); }

void sky() {
	vec3 d = EYEDIR;
	float up = clamp(d.y, 0.0, 1.0);
	vec3 col = mix(horizon_color.rgb, zenith_color.rgb, pow(up, 0.55));
	float sd = max(dot(d, LIGHT0_DIRECTION), 0.0);
	if (d.y > -0.02) {
		vec2 uv = d.xz / (max(d.y, 0.0) + 0.14) * cloud_scale;
		float n = fbm(uv + vec2(3.1, 1.7));
		float n2 = fbm(uv * 2.2 + 7.0);
		float cov = cloud_coverage - break_strength * pow(sd, 3.0) * 0.45;
		float cm = smoothstep(1.0 - cov - 0.12 * cloud_softness, 1.0 - cov + 0.22 * cloud_softness, n * 0.75 + n2 * 0.35);
		float thick = smoothstep(0.35, 0.85, n2);
		vec3 cc = mix(cloud_lit.rgb * cloud_brightness, cloud_shade.rgb, thick * 0.85);
		cc += sun_tint.rgb * pow(sd, 6.0) * (1.0 - thick) * 0.6;            // silver lining toward the sun
		float hz = smoothstep(-0.02, 0.22, d.y);
		col = mix(col, cc, cm * hz);
		col = mix(horizon_color.rgb, col, smoothstep(-0.02, 0.1, d.y));      // misty horizon band
		col = mix(col, haze_color.rgb, haze_amount * (1.0 - smoothstep(-0.02, 0.2, d.y)));
		col += sun_tint.rgb * (pow(sd, 10.0) * sun_glow * (1.0 - cm * 0.6) + pow(sd, 900.0) * sun_disk * (1.0 - cm));
	} else {
		col = mix(horizon_color.rgb * 0.8, ground_color.rgb, smoothstep(0.0, 0.25, -d.y));
	}
	COLOR = col * sky_energy;
}
