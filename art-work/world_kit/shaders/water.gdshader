// water.gdshader — Graphy 2 World Graphics Kit (ours). Creek + wetland water for Forward+.
// Depth-faded transparency, tinted absorption, scrolling procedural ripples, soft shore fade, flow direction uniform.
shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_back, diffuse_burley, specular_schlick_ggx;

uniform sampler2D depth_tex : hint_depth_texture, filter_linear_mipmap;
uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap;
uniform vec3 shallow_color : source_color = vec3(0.24, 0.27, 0.17);
uniform vec3 deep_color : source_color = vec3(0.035, 0.055, 0.04);
uniform float absorb_depth = 1.6;          // metres to reach deep colour
uniform float shore_fade = 0.35;           // metres of soft edge
uniform vec2 flow = vec2(0.0, -0.35);      // m/s (creek runs north = -z)
uniform float ripple_scale = 0.55;
uniform float ripple_strength : hint_range(0.0, 1.0) = 0.35;
uniform float refraction : hint_range(0.0, 0.1) = 0.025;
uniform float roughness_v : hint_range(0.0, 1.0) = 0.1;
uniform float scum_amount : hint_range(0.0, 1.0) = 0.0;  // wetland duckweed/scum patches
uniform vec3 scum_color : source_color = vec3(0.22, 0.28, 0.09);

varying vec3 w_pos;
float hash12(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
float vnoise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash12(i), hash12(i + vec2(1, 0)), u.x), mix(hash12(i + vec2(0, 1)), hash12(i + vec2(1, 1)), u.x), u.y);
}
float ripple_h(vec2 p, float t) {
	return vnoise(p * ripple_scale + flow * t * ripple_scale) * 0.6 + vnoise(p * ripple_scale * 2.7 - vec2(0.3, 0.7) * t + flow * t) * 0.4;
}
void vertex() { w_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float t = TIME;
	float e = 0.15;
	float h0 = ripple_h(w_pos.xz, t), hx = ripple_h(w_pos.xz + vec2(e, 0), t), hz = ripple_h(w_pos.xz + vec2(0, e), t);
	vec3 nw = normalize(vec3(-(hx - h0) / e * ripple_strength, 1.0, -(hz - h0) / e * ripple_strength));
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	// scene depth behind the surface
	float d_raw = texture(depth_tex, SCREEN_UV).r;
	vec4 vp = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, d_raw, 1.0); vp.xyz /= vp.w;
	float water_depth = max(0.0, -vp.z + VERTEX.z);
	float k = 1.0 - exp(-water_depth / absorb_depth);
	vec2 ruv = SCREEN_UV + nw.xz * refraction * clamp(water_depth, 0.0, 1.0);
	vec3 behind = textureLod(screen_tex, ruv, 1.0).rgb;
	vec3 col = mix(behind * shallow_color * 2.2, deep_color, k);
	float scum = scum_amount * smoothstep(0.55, 0.75, vnoise(w_pos.xz * 0.35) * 0.7 + vnoise(w_pos.xz * 1.7) * 0.3);
	ALBEDO = mix(vec3(0.0), scum_color, scum);
	EMISSION = col * (1.0 - scum);   // transmitted light (not lit again)
	ROUGHNESS = mix(roughness_v, 0.85, scum);
	METALLIC = 0.0;
	SPECULAR = 0.5;
	ALPHA = clamp(water_depth / shore_fade, 0.0, 1.0);
}
