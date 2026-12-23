shader_type spatial;
// Pass 3 eyes for the 3D leads (Graphy 2, Dec 16 2026). Original code.
// The eye glb is a UV sphere with the pole looking forward: UV.y = polar angle / 180 deg, UV.x = azimuth.
// Procedural, resolution-free iris (radial fibres, collarette, crypts, dark limbal ring, soft pupil edge) tinted
// from each lead's own eye texture; sclera keeps the texture's veins, warms and darkens toward the lids.
// Cornea: the geometric normal drives a glassy clearcoat; the iris normal is bent concave so it catches light on the
// side away from the key (the real "iris caustic"), plus a small crisp catchlight so eyes never read dead/flat.
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform sampler2D eye_tex : source_color, filter_linear_mipmap_anisotropic;
uniform vec3 iris_color : source_color = vec3(0.37, 0.215, 0.10);
uniform vec3 iris_tint : source_color = vec3(1.0);
uniform float iris_sat = 1.15;
uniform float iris_r = 0.158;        // iris edge, in UV.y (polar) units
uniform float pupil_r = 0.050;
uniform float sclera_bright = 0.86;
uniform vec3 sclera_tint : source_color = vec3(0.97, 0.94, 0.91);
uniform float catch_strength = 1.1;
uniform vec3 catch_dir = vec3(-0.30, 0.38, 0.87);   // view space (upper-left key, as in film)
uniform float catch_size = 0.9962;
uniform float lid_shadow = 0.0;   // pass 5: upper lid + lashes shade the top of the eyeball (0 = off, pass 3/4 look)
uniform int dbg_mode = 0;   // 1 = show polar coordinate bands, 2 = albedo only (unlit check)

float pnoise(float a, float seed) {   // periodic in a (radians): no seam at UV.x = 0/1
	float n = 0.0;
	for (int k = 1; k <= 6; k++) {
		float fk = float(k * k + 3);
		n += sin(a * fk + seed * float(k) * 1.7 + sin(a * float(k) + seed)) / sqrt(fk);
	}
	return n * 0.45;
}

void fragment() {
	float r = UV.y;
	float a = UV.x * 6.2831853;
	vec3 tex = texture(eye_tex, UV).rgb;
	// iris hue: each lead's own iris colour (measured from its eye texture, set by HeroSkin.EYES)
	vec3 hue = iris_color;
	hue = mix(vec3(dot(hue, vec3(0.299, 0.587, 0.114))), hue, iris_sat) * iris_tint;
	float t = clamp((r - pupil_r) / (iris_r - pupil_r), 0.0, 1.0);
	float fib = 0.5 + 0.5 * pnoise(a * 1.0 + t * 1.2, 3.1);
	float fib2 = 0.5 + 0.5 * pnoise(a * 1.0 - t * 0.7, 7.7);
	float fibres = mix(0.72, 1.22, fib * 0.6 + fib2 * 0.4);
	float collar = exp(-pow((t - 0.28) / 0.08, 2.0)) * (0.6 + 0.4 * fib2);
	float crypt = smoothstep(0.55, 0.9, fib * fib2 * 1.6) * smoothstep(0.35, 0.5, t) * (1.0 - smoothstep(0.8, 0.9, t));
	vec3 iris = hue * fibres * 1.25;
	iris = mix(iris, hue * 1.65 + vec3(0.04, 0.03, 0.0), collar * 0.55);       // lighter collarette ring
	iris *= 1.0 - crypt * 0.35;
	iris *= mix(1.0, 0.42, smoothstep(0.80, 1.0, t));                          // dark limbal ring
	iris = mix(vec3(0.012, 0.010, 0.010), iris, smoothstep(pupil_r - 0.004, pupil_r + 0.003, r));
	// sclera: texture veins, warmer and darker toward the lids/back
	float vein = clamp(1.0 - (tex.g / max(tex.r, 0.001)), 0.0, 0.4);
	vec3 scl = sclera_tint * sclera_bright * (1.0 - 0.9 * vein * smoothstep(0.18, 0.4, r));
	scl = mix(scl, scl * vec3(1.0, 0.88, 0.84), smoothstep(0.22, 0.45, r));
	scl *= mix(1.0, 0.72, smoothstep(0.14, 0.42, r));
	float limb = smoothstep(iris_r - 0.004, iris_r + 0.012, r);
	ALBEDO = mix(iris, scl, limb);
	// pass 5: the upper lid shadows the top of the eye (world-up facing part of the ball), so the eye sits in its
	// socket instead of reading as a lit marble
	vec3 wn = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float upper = smoothstep(-0.10, 0.55, wn.y) * lid_shadow;
	ALBEDO *= 1.0 - upper * mix(0.55, 0.85, limb);
	// concave iris normal under the convex cornea (tangent space: lean toward the pupil)
	float lean = (1.0 - limb) * 0.30 * smoothstep(0.0, 1.0, t);
	vec2 dir = vec2(cos(a), sin(a));
	NORMAL_MAP = normalize(vec3(-dir * lean, 1.0)) * 0.5 + 0.5;
	ROUGHNESS = mix(0.10, 0.26, limb);
	SPECULAR = 0.32;
	CLEARCOAT = 0.7 * (1.0 - upper * 0.6);
	CLEARCOAT_ROUGHNESS = 0.03;
	// crisp catchlight on the cornea
	vec3 rv = reflect(-VIEW, normalize(NORMAL));
	float c = smoothstep(catch_size, catch_size + 0.0008, dot(rv, normalize(catch_dir)));
	EMISSION = vec3(c * catch_strength * (1.0 - limb * 0.7) * (1.0 - upper * 0.8));
	if (dbg_mode == 1) { ALBEDO = vec3(fract(r * 10.0), fract(UV.x * 4.0), 0.0); EMISSION = vec3(0.0); }
	if (dbg_mode == 2) { EMISSION = ALBEDO; ALBEDO = vec3(0.0); }
}
