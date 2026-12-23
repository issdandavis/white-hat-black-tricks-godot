// Lampwell pool water (Graphy 2, ours). Almost still: one slow 4 s "breath" (8 mm) + fine ripples in the normal only.
// Deep green-teal #0B2E36, strong sky reflection at grazing angles, rough 0.06-0.12. Assign to lw_lampwell_16m_water_LOD*.
shader_type spatial;
render_mode cull_back;
uniform vec3 deep : source_color = vec3(0.043, 0.180, 0.212);      // #0B2E36
uniform vec3 lamp_glow : source_color = vec3(0.910, 0.839, 0.627); // #E8D6A0 (the submerged lamp)
uniform float roughness_v = 0.08;
uniform float breath_m = 0.008;
uniform float ripple_strength = 0.12;
uniform float glow_radius = 2.2;
varying vec3 wpos;
void vertex() {
	VERTEX.y += sin(TIME * 1.5708) * breath_m;   // 4 s period
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec2 p = wpos.xz;
	float t = TIME * 0.25;
	vec2 n = vec2(sin(p.x * 3.1 + t) + sin(p.y * 2.3 - t * 1.3), cos(p.y * 3.7 + t * 0.7) + cos(p.x * 2.9 - t)) * 0.25;
	NORMAL_MAP = normalize(vec3(n * ripple_strength, 1.0)) * 0.5 + 0.5;
	float r = length((inverse(MODEL_MATRIX) * vec4(wpos, 1.0)).xz);
	ALBEDO = deep;
	EMISSION = lamp_glow * 0.35 * smoothstep(glow_radius, 0.0, r);
	METALLIC = 0.0; ROUGHNESS = roughness_v; SPECULAR = 0.6;
}
