shader_type spatial;
// Cloth for the 3D leads. Graphy 2, Dec 11 2026. Original code.
// Authored albedo/normal + a tiling weave detail normal per fabric (knit, denim twill, jersey, canvas, leather),
// per-fabric roughness, soft fabric sheen (rim; leather gets tight spec instead), wrap diffuse for soft fabric.
// The detail fades out with distance through mipmaps (and fully past detail_fade_end) so it never moires.
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_lambert_wrap, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic;
uniform vec4 albedo_tint : source_color = vec4(1.0);
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic;
uniform float normal_strength = 1.0;
uniform sampler2D weave_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float weave_scale = 40.0;
uniform float weave_strength = 0.45;
uniform float roughness_val = 0.85;
uniform float specular_level = 0.3;
uniform float sheen = 0.3;          // fabric fuzz at grazing angles
uniform float sheen_tint = 0.7;
uniform float detail_fade_end = 9.0; // metres
// pass 3 (Dec 16): the weave also drives fibre cavities (albedo) and roughness, plus a soft large-scale
// wear/lint variation, so fabric stops reading as one flat plastic value
uniform bool p3_detail = false;
uniform sampler2D grime_tex : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform float grime_scale = 2.5;
uniform float grime_amt = 0.07;
uniform float weave_cavity = 0.22;
uniform float weave_rough = 0.10;

void fragment() {
	ALBEDO = texture(albedo_tex, UV).rgb * albedo_tint.rgb;
	vec3 n1 = vec3(texture(normal_tex, UV).xy * 2.0 - 1.0, 0.0);
	n1.xy *= normal_strength;
	n1.z = sqrt(max(0.0, 1.0 - dot(n1.xy, n1.xy)));
	float fade = 1.0 - smoothstep(detail_fade_end * 0.5, detail_fade_end, -VERTEX.z);
	vec3 n2 = vec3(texture(weave_tex, UV * weave_scale).xy * 2.0 - 1.0, 0.0);
	n2.xy *= weave_strength * fade;
	n2.z = sqrt(max(0.0, 1.0 - dot(n2.xy, n2.xy)));
	n1.z += 1.0;
	n2.xy = -n2.xy;
	NORMAL_MAP = normalize(n1 * dot(n1, n2) / n1.z - n2) * 0.5 + 0.5;
	ROUGHNESS = roughness_val;
	if (p3_detail) {
		float w = clamp(length(n2.xy) * 2.2, 0.0, 1.0);
		float g = texture(grime_tex, UV * grime_scale).r - 0.5;
		ALBEDO *= (1.0 - weave_cavity * w * fade) * (1.0 + g * grime_amt * 2.0);
		ROUGHNESS = clamp(roughness_val + weave_rough * (w - 0.3) * fade - g * 0.08, 0.3, 1.0);
	}
	METALLIC = 0.0;
	SPECULAR = specular_level;
	RIM = sheen;
	RIM_TINT = sheen_tint;
}
