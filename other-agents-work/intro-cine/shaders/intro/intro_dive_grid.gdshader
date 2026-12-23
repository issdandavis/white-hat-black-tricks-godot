shader_type spatial;
render_mode unshaded, cull_disabled;
// Graphy 2 (Dec 16): dive-world floor for the cinematic intro. Original. Green digital grid with a
// pulse ring driven by the script (uniform pulse_t) so Movie Maker renders it frame-exact.
uniform vec3 base_col : source_color = vec3(0.01, 0.035, 0.025);
uniform vec3 line_col : source_color = vec3(0.25, 1.0, 0.55);
uniform float cell = 2.0;
uniform float pulse_t = 0.0;
uniform float fade_r = 38.0;
varying vec3 wpos;
void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float gridline(vec2 p, float c, float w) {
	vec2 g = abs(fract(p / c - 0.5) - 0.5) / fwidth(p / c);
	return 1.0 - clamp(min(g.x, g.y) - w, 0.0, 1.0);
}
void fragment() {
	vec2 p = wpos.xz - (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xz;
	float r = length(p);
	float big = gridline(p, cell * 4.0, 0.6);
	float small = gridline(p, cell, 0.0) * 0.35;
	float ring = exp(-pow((r - mod(pulse_t * 9.0, 46.0)) * 0.6, 2.0));
	float fade = 1.0 - smoothstep(fade_r * 0.4, fade_r, r);
	float l = max(big, small) * fade;
	ALBEDO = base_col + line_col * (l * (0.55 + 1.6 * ring) + ring * 0.12 * fade);
	EMISSION = line_col * l * (0.8 + 2.5 * ring);
}
