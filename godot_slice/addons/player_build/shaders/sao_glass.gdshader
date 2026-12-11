// Frosted dark-glass HUD panel with a crisp #5CE1E6 border and soft outer glow (SAO menu look). MIT, original.
// The ColorRect is the panel grown by `pad` px on every side so the glow has room.
shader_type canvas_item;

uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap;
uniform vec4 tint : source_color = vec4(0.024, 0.047, 0.071, 0.74);
uniform vec4 border_color : source_color = vec4(0.361, 0.882, 0.902, 1.0);
uniform vec2 rect_size = vec2(260.0, 400.0);   // the ColorRect size in px (panel + 2 * pad)
uniform float pad = 12.0;
uniform float radius = 10.0;
uniform float border = 1.5;
uniform float blur_lod = 2.8;
uniform float glow = 0.45;

float sd_round_box(vec2 p, vec2 b, float r) {
	vec2 q = abs(p) - b + vec2(r);
	return min(max(q.x, q.y), 0.0) + length(max(q, vec2(0.0))) - r;
}

void fragment() {
	vec2 p = UV * rect_size - rect_size * 0.5;
	vec2 hb = rect_size * 0.5 - vec2(pad);
	float d = sd_round_box(p, hb, radius);
	float inside = 1.0 - smoothstep(-0.5, 0.5, d);
	float edge = 1.0 - smoothstep(0.0, 1.0, abs(d + border * 0.5) - border * 0.5);
	float outer = (1.0 - smoothstep(0.0, pad, d)) * step(0.0, d) * glow;
	vec3 bg = textureLod(screen_tex, SCREEN_UV, blur_lod).rgb;
	float sheen = 0.06 * (1.0 - UV.y) + 0.035 * smoothstep(0.0, 1.0, 1.0 - abs(UV.x - 0.15) * 3.0);
	vec3 glass = mix(bg, tint.rgb, tint.a) + vec3(sheen);
	vec3 col = mix(glass, border_color.rgb, edge);
	float a = max(inside, edge);
	col = mix(border_color.rgb, col, step(0.001, a));
	COLOR = vec4(col, max(a, outer * outer));
}
