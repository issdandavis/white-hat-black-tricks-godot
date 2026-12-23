shader_type spatial;
// Pass 5 scalp hair shell for the 3D leads (Graphy 2, Dec 16 2026). Original code.
// The shell is the scalp pushed out along its normal (thick on the crown, tapering to ~0 at the hairline) and it
// samples the SAME painted face/scalp albedo as the skin, so the feathered painted hairline and the shell edge
// line up exactly (no card edges, no helmet step). The hair flow is baked per vertex in COLOR.rgb (model space),
// and drives a two-lobe Kajiya-Kay strand highlight; COLOR.a = hair density (1 = full hair, 0 = hairline edge).
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_lambert_wrap, specular_schlick_ggx;
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, hint_default_white;
uniform vec3 tint : source_color = vec3(1.0);
uniform float roughness_val = 0.58;
uniform float wrap = 0.40;
uniform vec3 spec1_color : source_color = vec3(1.0, 0.96, 0.90);
uniform float spec1_amt = 0.09;
uniform float spec1_exp = 110.0;
uniform float spec1_shift = 0.10;
uniform float spec2_amt = 0.12;
uniform float spec2_exp = 22.0;
uniform float spec2_shift = -0.08;
uniform float edge_spec = 0.25;     // less sheen on the thin hairline hairs
varying vec3 v_flow;
varying float v_dens;
void vertex() {
	v_flow = (MODELVIEW_MATRIX * vec4(COLOR.rgb * 2.0 - 1.0, 0.0)).xyz;
	v_dens = COLOR.a;
}
void fragment() {
	ALBEDO = texture(albedo_tex, UV).rgb * tint;
	ROUGHNESS = roughness_val;
	SPECULAR = 0.12;
}
void light() {
	float ndl = dot(NORMAL, LIGHT);
	float diff = max((ndl + wrap) / (1.0 + wrap), 0.0);
	DIFFUSE_LIGHT += diff * ATTENUATION * LIGHT_COLOR / PI;
	vec3 f = v_flow;
	vec3 T = normalize(f - NORMAL * dot(f, NORMAL) + vec3(1e-5));
	vec3 H = normalize(LIGHT + VIEW);
	vec3 t1 = normalize(T + NORMAL * spec1_shift);
	vec3 t2 = normalize(T + NORMAL * spec2_shift);
	float th1 = dot(t1, H);
	float th2 = dot(t2, H);
	float s1 = pow(sqrt(max(1.0 - th1 * th1, 0.0)), spec1_exp);
	float s2 = pow(sqrt(max(1.0 - th2 * th2, 0.0)), spec2_exp);
	float vis = smoothstep(-0.1, 0.35, ndl) * mix(edge_spec, 1.0, smoothstep(0.2, 0.9, v_dens));
	SPECULAR_LIGHT += (s1 * spec1_amt * spec1_color + s2 * spec2_amt * ALBEDO) * vis * ATTENUATION * LIGHT_COLOR / PI;
}
