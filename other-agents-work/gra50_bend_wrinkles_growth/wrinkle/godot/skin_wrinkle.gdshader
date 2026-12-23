// Bend-driven skin wrinkles for White Hat, Black Tricks (prototype).
// Stiff-film-on-soft-substrate wrinkling, J. Appl. Phys. 127, 111101 (2020), eqs. 2-4:
//   lambda = 2*pi*h * (Ebf / (3*Ebs))^(1/3)
//   eps_c  = 1/4 * (3*Ebs / Ebf)^(2/3)
//   A      = h * sqrt(eps/eps_c - 1)   if eps > eps_c, else 0
// Mesh data baked by bake_wrinkle_attrs.py:
//   UV2 = (t, depth): t = distance along finger from joint centre (m), depth = distance from bone axis toward palm (m)
//   COLOR = (ownership, joint zone half length m, (slot+0.5)/32, palm factor 0..1)   [packed by pack_godot_attrs.py]
//   (Blender uses UV3 for palm/slot; Godot Compatibility has no UV3, so they are packed into COLOR.b/a.)
// joint_flex: 32x1 texture, pixel slot holds the joint flexion (radians, + = bending toward palm) in R.
shader_type spatial;
render_mode cull_disabled;

uniform sampler2D albedo_tex : source_color;
uniform vec4 base_tint : source_color = vec4(1.0);
uniform sampler2D joint_flex : filter_nearest, repeat_disable;
uniform float h_film = 0.0004;          // outer skin layer thickness (m)
uniform float E_film = 100000.0;        // Pa
uniform float nu_film = 0.45;
uniform float E_substrate = 10000.0;    // Pa
uniform float nu_substrate = 0.45;
uniform float crease_sigma_frac = 0.11; // crease half-width as fraction of wavelength (soft, thin lines)
uniform float depth_gain = 1.0;
uniform float normal_gain = 0.5;
uniform float strength = 0.50;        // visual strength of the crease depth (1 = full formula amplitude)
uniform float envelope_width = 0.40;  // joint envelope width as a fraction of the zone half length (fewer, joint-centred creases)
uniform float aa_fade_start = 0.18;   // wavelengths per pixel where creases start to fade (anti-speckle)
uniform float aa_fade_end = 0.45;
uniform float darken = 0.22;
uniform bool wrinkles_enabled = true;
uniform int debug_mode = 0; // 0 normal, 1 flex, 2 slot, 3 depth, 4 palm, 5 strain

varying float v_flex;
varying vec4 v_col;

void vertex() {
	float slot = floor(COLOR.b * 32.0);
	v_flex = 0.0;
	if (slot > 0.5) {
		v_flex = max(texture(joint_flex, vec2((slot + 0.5) / 32.0, 0.5)).r, 0.0);
	}
	v_col = COLOR;
}

void fragment() {
	vec4 alb = texture(albedo_tex, UV) * base_tint;
	float t = UV2.x;
	float depth = 1.0 - UV2.y;  // glTF flips V
	float palm = v_col.a;
	float slot = floor(COLOR.b * 32.0);
	float own = v_col.r;
	float half_len = max(v_col.g, 0.003);

	float Ebf = E_film / (1.0 - nu_film * nu_film);
	float Ebs = E_substrate / (1.0 - nu_substrate * nu_substrate);
	float lambda = 2.0 * PI * h_film * pow(Ebf / (3.0 * Ebs), 1.0 / 3.0);
	float eps_c = 0.25 * pow(3.0 * Ebs / Ebf, 2.0 / 3.0);

	// skin compression on the palm side of the bending joint
	float strain = v_flex * max(depth, 0.0) / max(2.0 * half_len, 0.004) * own;
	float amp = 0.0;
	if (strain > eps_c) {
		amp = h_film * depth_gain * sqrt(strain / eps_c - 1.0);
	}
	float x = t / half_len;
	float xe = x / envelope_width;
	float env = exp(-xe * xe);
	float mask = env * palm * (slot > 0.5 ? 1.0 : 0.0);
	if (!wrinkles_enabled) { mask = 0.0; }

	// narrow grooves every lambda along the finger
	float ph = t / lambda;
	float d = fract(ph + 0.5) - 0.5;
	float g = exp(-pow(d / crease_sigma_frac, 2.0));
	float height; // anti-aliasing: fade creases that are smaller than a pixel (stops speckle / hatching noise)
	float fw = fwidth(ph);
	float aa = 1.0 - smoothstep(aa_fade_start, aa_fade_end, fw);
	height = -amp * strength * g * mask * aa;             // metres, negative = groove

	// screen-space bump from the height field (same idea as Blender's bump node)
	vec3 dpdx = dFdx(VERTEX);
	vec3 dpdy = dFdy(VERTEX);
	float dhdx = dFdx(height);
	float dhdy = dFdy(height);
	vec3 r1 = cross(dpdy, NORMAL);
	vec3 r2 = cross(NORMAL, dpdx);
	float det = dot(dpdx, r1);
	vec3 grad = sign(det) * (dhdx * r1 + dhdy * r2);
	vec3 n_view = normalize(abs(det) * NORMAL - normal_gain * grad);

	if (debug_mode > 0) {
		float dbg = 0.0;
		if (debug_mode == 1) { dbg = v_flex; }
		if (debug_mode == 2) { dbg = floor(COLOR.b * 32.0) / 30.0; }
		if (debug_mode == 3) { dbg = 0.5 + depth * 25.0; }
		if (debug_mode == 4) { dbg = palm; }
		if (debug_mode == 5) { dbg = strain * 3.0; }
		ALBEDO = vec3(dbg);
		EMISSION = vec3(dbg);
	} else {
		NORMAL = n_view;
		ALBEDO = alb.rgb * (1.0 - darken * g * mask * aa * min(amp * strength / h_film, 1.0));
		ROUGHNESS = 0.6;
	}
}
