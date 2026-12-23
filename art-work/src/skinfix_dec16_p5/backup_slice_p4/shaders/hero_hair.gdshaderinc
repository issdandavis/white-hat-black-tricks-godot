// Pass 3 hair for the 3D leads (Graphy 2, Dec 16 2026). Original code.
// Kajiya-Kay style two-lobe strand highlight along the hair flow (the authored flow map when the lead has one,
// else the card's V axis): a tight, near-white primary shifted toward the tip and a wider, hair-coloured secondary
// shifted toward the root, broken up per strand so it glints instead of banding like plastic. Wrap diffuse keeps
// dark hair from going to a black blob. Opaque core with alpha scissor + alpha-to-coverage (cards) or solid (shell).

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, hint_default_white;
uniform vec4 albedo_color : source_color = vec4(1.0);
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic;
uniform bool has_normal = false;
uniform sampler2D flow_tex : filter_linear_mipmap;
uniform bool has_flow = false;
uniform bool use_alpha = true;
uniform float alpha_cut = 0.62;
uniform float roughness_val = 0.62;
uniform float wrap = 0.45;
uniform vec3 spec1_color : source_color = vec3(1.0, 0.97, 0.92);
uniform float spec1_amt = 0.06;
uniform float spec1_exp = 90.0;
uniform float spec1_shift = 0.12;
uniform float spec2_amt = 0.10;
uniform float spec2_exp = 18.0;
uniform float spec2_shift = -0.10;
uniform float strand_var = 0.14;      // per-strand value jitter
uniform float strand_freq = 160.0;
uniform float root_dark = 0.12;

varying vec3 strand_t;
varying float strand_j;

float h11(float x) { return fract(sin(x * 127.1) * 43758.5453); }

void fragment() {
	vec4 tx = texture(albedo_tex, UV);
	float sid = floor(UV.x * strand_freq);
	float j = h11(sid) * 0.7 + h11(sid * 1.37 + floor(UV.y * 6.0)) * 0.3;
	vec3 alb = tx.rgb * albedo_color.rgb * (1.0 + (j - 0.5) * 2.0 * strand_var);
	alb *= 1.0 - root_dark * (1.0 - smoothstep(0.0, 0.35, UV.y));
	ALBEDO = alb;
#ifdef CARDS
	if (use_alpha) {
		ALPHA = tx.a * albedo_color.a;
		ALPHA_SCISSOR_THRESHOLD = alpha_cut;
		ALPHA_ANTIALIASING_EDGE = 0.5;
		ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(albedo_tex, 0));
	}
#endif
	if (has_normal) {
		NORMAL_MAP = texture(normal_tex, UV).rgb;
	}
	vec3 t = BINORMAL;
	if (has_flow) {
		vec2 f = texture(flow_tex, UV).rg * 2.0 - 1.0;
		if (dot(f, f) > 0.01) t = normalize(TANGENT * f.x + BINORMAL * f.y);
	}
	strand_t = t;
	strand_j = j;
	ROUGHNESS = roughness_val;
	SPECULAR = 0.2;
}

void light() {
	float ndl = dot(NORMAL, LIGHT);
	float diff = max((ndl + wrap) / (1.0 + wrap), 0.0);
	DIFFUSE_LIGHT += diff * ATTENUATION * LIGHT_COLOR / PI;
	vec3 T = normalize(strand_t - NORMAL * dot(strand_t, NORMAL));
	vec3 H = normalize(LIGHT + VIEW);
	vec3 t1 = normalize(T + NORMAL * (spec1_shift + (strand_j - 0.5) * 0.12));
	vec3 t2 = normalize(T + NORMAL * (spec2_shift + (strand_j - 0.5) * 0.2));
	float th1 = dot(t1, H);
	float th2 = dot(t2, H);
	float s1 = pow(sqrt(max(1.0 - th1 * th1, 0.0)), spec1_exp);
	float s2 = pow(sqrt(max(1.0 - th2 * th2, 0.0)), spec2_exp) * (0.55 + 0.9 * strand_j);
	float vis = smoothstep(-0.1, 0.35, ndl);
	SPECULAR_LIGHT += (s1 * spec1_amt * spec1_color + s2 * spec2_amt * ALBEDO) * vis * ATTENUATION * LIGHT_COLOR / PI;
}
