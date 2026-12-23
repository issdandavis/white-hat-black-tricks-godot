// Materialize / shatter glow drawn as material_overlay on kit props (their own materials stay untouched). MIT, original.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_back, shadows_disabled, fog_disabled;

uniform vec4 glow_color : source_color = vec4(0.361, 0.882, 0.902, 1.0);
uniform float band_width = 0.12;
instance uniform float progress = 1.0;
instance uniform float dissolve = 0.0;
instance uniform float y_min = 0.0;
instance uniform float y_max = 4.0;

varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float h = clamp((wpos.y - y_min) / max(y_max - y_min, 0.01), 0.0, 1.0);
	float front = dissolve > 0.5 ? 1.0 - progress * 1.3 + 0.15 : progress * 1.3 - 0.15;
	float band = 1.0 - smoothstep(0.0, band_width, abs(h - front));
	vec3 g = abs(fract(wpos * 2.0 + 0.5) - 0.5) * 0.5;
	float lat = 1.0 - smoothstep(0.01, 0.025, min(min(g.x, g.y), g.z));
	float ahead = dissolve > 0.5 ? step(h, front) : step(front, h);
	float k = band * 2.5 + lat * ahead * 0.9;
	k *= step(progress, 0.999) + dissolve;
	ALBEDO = glow_color.rgb * k;
	ALPHA = clamp(k, 0.0, 1.0);
}
