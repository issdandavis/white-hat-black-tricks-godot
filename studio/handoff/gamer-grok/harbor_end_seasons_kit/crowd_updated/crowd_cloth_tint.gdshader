shader_type spatial;
// Crowd clothing re-tint for the shared 55-bone NPC rig (Tier 0/1). Keeps the garment's own
// texture detail (folds, knit, seams) but moves its colour to a palette tint, so one body
// mesh reads as many different Harbor End locals. PBR only: no toon ramp, no outline.
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform vec4 base_color : source_color = vec4(1.0);
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool use_albedo_tex = false;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool use_normal_tex = false;
uniform float normal_depth = 1.0;
uniform sampler2D roughness_tex : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform bool use_roughness_tex = false;
uniform vec4 roughness_channel = vec4(1.0, 0.0, 0.0, 0.0);
uniform float roughness : hint_range(0.0, 1.0) = 0.85;
uniform vec4 tint : source_color = vec4(0.5, 0.5, 0.5, 1.0);
uniform float tint_amount : hint_range(0.0, 1.0) = 0.85;
uniform float src_mean_lum = 0.3;   // mean linear luminance of the source albedo (set by the agent)
uniform float damp = 0.0;           // rain dampness: darkens + slightly glossier cloth
// Seasons (Dec 2026); 0 = off. quilt: horizontal puffer baffles (winter); plaid: flannel check (fall).
uniform float quilt : hint_range(0.0, 1.0) = 0.0;
uniform float quilt_pitch = 0.085;
uniform float plaid : hint_range(0.0, 1.0) = 0.0;
uniform vec4 plaid_color : source_color = vec4(0.1, 0.1, 0.12, 1.0);
varying vec3 v_obj;

void vertex() {
	v_obj = VERTEX;
}

void fragment() {
	vec3 c = base_color.rgb;
	if (use_albedo_tex) {
		c *= texture(albedo_tex, UV).rgb;
	}
	float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
	vec3 recol = tint.rgb * clamp(l / max(src_mean_lum, 0.02), 0.0, 2.2);
	vec3 a = mix(c, recol, tint_amount);
	if (plaid > 0.001) {
		float px = abs(fract(v_obj.x / 0.07 + 0.5) - 0.5);
		float py = abs(fract(v_obj.y / 0.07 + 0.5) - 0.5);
		float bx = 1.0 - smoothstep(0.12, 0.2, px);
		float by = 1.0 - smoothstep(0.12, 0.2, py);
		float fine = (1.0 - smoothstep(0.02, 0.05, abs(fract(v_obj.x / 0.07) - 0.5))) * 0.35;
		a = mix(a, plaid_color.rgb, plaid * clamp(bx * 0.45 + by * 0.45 + bx * by * 0.3 + fine, 0.0, 0.85));
	}
	float qb = 0.0;
	if (quilt > 0.001) {
		float f = fract(v_obj.y / quilt_pitch);
		qb = sin(f * 3.14159);
		a *= mix(1.0, 0.86 + 0.16 * qb, quilt);
	}
	ALBEDO = a * (1.0 - 0.18 * damp);
	float r = roughness;
	if (use_roughness_tex) {
		r *= dot(texture(roughness_tex, UV), roughness_channel);
	}
	ROUGHNESS = clamp(r - 0.12 * damp - 0.3 * quilt, 0.05, 1.0);
	METALLIC = 0.0;
	SPECULAR = 0.5;
	if (use_normal_tex) {
		NORMAL_MAP = texture(normal_tex, UV).rgb;
		NORMAL_MAP_DEPTH = normal_depth;
	}
	if (quilt > 0.001) {
		float f = fract(v_obj.y / quilt_pitch);
		vec3 up_v = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
		NORMAL = normalize(NORMAL + up_v * cos(f * 3.14159) * 0.4 * quilt);
	}
}
