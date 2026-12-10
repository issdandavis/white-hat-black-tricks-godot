// tree_billboard.gdshader — far-LOD crossed-quad trees (Graphy 2 World Graphics Kit, ours).
// Alpha-tested, double-sided, with a fixed sky-facing normal so both sides of each quad shade the same
// (no black/white flicker between the two crossed cards) and per-instance colour variation from the MultiMesh.
shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, diffuse_burley, specular_disabled;
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float alpha_cut : hint_range(0.0, 1.0) = 0.5;
uniform float albedo_scale = 0.58;
varying vec3 tint;
void vertex() { tint = COLOR.rgb; }
void fragment() {
	vec4 a = texture(albedo_tex, UV);
	ALBEDO = a.rgb * tint * albedo_scale;
	ALPHA = a.a;
	ALPHA_SCISSOR_THRESHOLD = alpha_cut;
	vec3 n_w = normalize(vec3(0.0, 1.0, 0.0) + (INV_VIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz * 0.45);
	NORMAL = normalize((VIEW_MATRIX * vec4(n_w, 0.0)).xyz);
	ROUGHNESS = 0.95;
}
