// Harbor End blossom / shrub foliage cards (Graphy 2, original). Godot 4.7 Forward+.
// Double-sided alpha-scissor cards with canopy-spherical normals (soft volume, no flat card look),
// backlight translucency for the petals, interior self-shadowing and gentle wind sway.
// Realistic PBR shading: no toon ramps, no outlines.
// Seasons (Dec 2026): recolor_amount re-paints the blossom / shrub atlas into a 3-colour leaf palette
// (summer greens, autumn gold / rust / burnt orange) by per-cluster noise while keeping the atlas's own
// light/dark card detail. recolor_amount = 0 is the original pink spring canopy.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_burley, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec4 tint : source_color = vec4(1.0);
uniform float alpha_cut : hint_range(0.0, 1.0) = 0.42;
group_uniforms shape;
uniform vec3 canopy_center = vec3(0.0, 5.0, 0.0);   // object space; the dresser sets it from the mesh AABB
uniform float canopy_radius = 4.5;
uniform float spherical_normals : hint_range(0.0, 1.0) = 0.75;
uniform float up_bias : hint_range(0.0, 1.0) = 0.0;
uniform float inner_shadow : hint_range(0.0, 1.0) = 0.4;
group_uniforms light;
uniform vec4 backlight_color : source_color = vec4(1.0, 0.62, 0.72, 1.0);
uniform float backlight_strength : hint_range(0.0, 2.0) = 0.65;
uniform float roughness_val : hint_range(0.0, 1.0) = 0.62;
uniform float hue_variation : hint_range(0.0, 0.5) = 0.1;
group_uniforms season;
uniform float recolor_amount : hint_range(0.0, 1.0) = 0.0;
uniform vec4 leaf_a : source_color = vec4(0.17, 0.36, 0.10, 1.0);
uniform vec4 leaf_b : source_color = vec4(0.25, 0.45, 0.13, 1.0);
uniform vec4 leaf_c : source_color = vec4(0.12, 0.28, 0.08, 1.0);
uniform float palette_scale = 0.55;
uniform float atlas_mean_lum = 0.5;
group_uniforms wind;
uniform float wind_strength = 0.05;
uniform float wind_speed = 1.2;
uniform vec2 wind_dir = vec2(1.0, 0.35);
group_uniforms;

varying float v_depth;
varying vec3 v_wp;

float hash12(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
float vnoise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash12(i), hash12(i + vec2(1.0, 0.0)), u.x), mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), u.x), u.y);
}
float fbm(vec2 p) { float a = 0.5; float s = 0.0; for (int i = 0; i < 5; i++) { s += a * vnoise(p); p = p * 2.03 + vec2(1.7, 9.2); a *= 0.5; } return s; }
vec2 vgrad(vec2 q) { float e = 0.35; return vec2(vnoise(q + vec2(e, 0.0)) - vnoise(q - vec2(e, 0.0)), vnoise(q + vec2(0.0, e)) - vnoise(q - vec2(0.0, e))); }

void vertex() {
	vec3 rel = VERTEX - canopy_center;
	float r = length(rel);
	vec3 n = normalize(mix(NORMAL, rel / max(r, 0.001), spherical_normals));
	NORMAL = normalize(mix(n, vec3(0.0, 1.0, 0.0), up_bias));
	v_depth = clamp(r / max(canopy_radius, 0.01), 0.0, 1.0);
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_wp = wp;
	float ph = dot(wp.xz, vec2(0.37, 0.71));
	float sway = sin(TIME * wind_speed + ph) * 0.6 + sin(TIME * wind_speed * 2.3 + ph * 1.7) * 0.4;
	float reach = 0.3 + max(VERTEX.y, 0.0) * 0.15;
	VERTEX.xz += normalize(wind_dir) * sway * wind_strength * reach;
	VERTEX.y += sin(TIME * wind_speed * 1.7 + ph * 2.1) * wind_strength * 0.3 * reach;
}

void fragment() {
	vec4 t = texture(albedo_tex, UV);
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;   // keep the outward canopy normal on both sides of the card
	}
	float hv = vnoise(v_wp.xz * 0.45 + v_wp.y * 0.3) - 0.5;
	vec3 c = t.rgb * tint.rgb * (1.0 + hv * hue_variation * 2.0);
	if (recolor_amount > 0.001) {
		float lum = dot(t.rgb, vec3(0.2126, 0.7152, 0.0722));
		float shade = clamp(lum / max(atlas_mean_lum, 0.05), 0.35, 1.3);
		float pn = vnoise(v_wp.xz * palette_scale + v_wp.y * 0.4) * 0.7 + vnoise(v_wp.xz * palette_scale * 4.3 + 3.0) * 0.3;
		vec3 pal = mix(leaf_a.rgb, leaf_c.rgb, smoothstep(0.4, 0.5, pn));
		pal = mix(pal, leaf_b.rgb, smoothstep(0.56, 0.64, pn));
		c = mix(c, pal * shade * (1.0 + hv * hue_variation * 2.0), recolor_amount);
	}
	c *= mix(1.0 - inner_shadow, 1.0, smoothstep(0.15, 0.95, v_depth));
	ALBEDO = c;
	ALPHA = t.a;
	ALPHA_SCISSOR_THRESHOLD = alpha_cut;
	ALPHA_ANTIALIASING_EDGE = 0.25;
	ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(albedo_tex, 0));
	ROUGHNESS = roughness_val;
	SPECULAR = 0.35;
	BACKLIGHT = backlight_color.rgb * backlight_strength * (0.4 + 0.6 * t.rgb);
	AO = mix(0.55, 1.0, smoothstep(0.1, 0.9, v_depth));
	AO_LIGHT_AFFECT = 0.3;
}
