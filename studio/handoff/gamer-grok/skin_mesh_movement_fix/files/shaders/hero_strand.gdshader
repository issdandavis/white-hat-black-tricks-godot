shader_type spatial;
// Pass 3 brows + lashes (Graphy 2, Dec 16 2026). Original code. Alpha-blended strands (no scissor speckle) with
// a contrast curve on coverage, so the brow reads as a clean shape from 3.8 m and as hairs up close; slight
// per-hair darkening at the roots and a soft sheen.
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_lambert_wrap, specular_schlick_ggx;
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, hint_default_white;
uniform vec4 albedo_color : source_color = vec4(1.0);
uniform float alpha_lo = 0.10;
uniform float alpha_hi = 0.55;
uniform float opacity = 1.0;
uniform float darken = 0.85;
uniform float roughness_val = 0.6;
void fragment() {
	vec4 tx = texture(albedo_tex, UV);
	ALBEDO = tx.rgb * albedo_color.rgb * darken;
	ALPHA = smoothstep(alpha_lo, alpha_hi, tx.a * albedo_color.a) * opacity;
	ROUGHNESS = roughness_val;
	SPECULAR = 0.3;
}
