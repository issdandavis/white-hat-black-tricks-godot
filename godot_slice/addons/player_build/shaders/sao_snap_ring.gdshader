// Ground snap reticle under the ghost: footprint outline with corner brackets + a rotating hex ring at the centre.
// MIT, original.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;

uniform vec4 color : source_color = vec4(0.361, 0.882, 0.902, 1.0);
uniform vec4 blocked_color : source_color = vec4(0.910, 0.160, 0.240, 1.0);
uniform float blocked : hint_range(0.0, 1.0) = 0.0;
uniform vec2 size = vec2(4.0, 4.0);      // plane size in metres (footprint + margin)
uniform vec2 footprint = vec2(3.6, 3.6);

float hex_dist(vec2 p) {
	p = abs(p);
	return max(dot(p, vec2(0.8660254, 0.5)), p.y);
}

void fragment() {
	vec2 p = (UV - 0.5) * size;
	vec2 hf = footprint * 0.5;
	vec2 q = abs(p) - hf;
	float box_d = abs(max(q.x, q.y));
	float outline = (1.0 - smoothstep(0.02, 0.06, box_d)) * 0.55;
	vec2 cq = abs(p) - (hf - vec2(0.45));
	float bracket = (1.0 - smoothstep(0.03, 0.08, box_d)) * step(0.0, max(cq.x, cq.y)) * step(0.0, min(cq.x, cq.y));
	float t = TIME * 0.9;
	mat2 rot = mat2(vec2(cos(t), -sin(t)), vec2(sin(t), cos(t)));
	float hr = min(0.55, min(hf.x, hf.y) * 0.45);
	float hd = hex_dist(rot * p);
	float hex = 1.0 - smoothstep(0.015, 0.05, abs(hd - hr));
	float ang = atan(p.y, p.x) + t * 2.0;
	float ticks = (1.0 - smoothstep(0.02, 0.05, abs(length(p) - hr * 1.45))) * step(0.6, fract(ang * 1.909859));
	float pulse = 0.75 + 0.25 * sin(TIME * (blocked > 0.5 ? 9.0 : 3.0));
	vec3 c = mix(color.rgb, blocked_color.rgb, blocked);
	float k = (outline + bracket * 1.2 + hex + ticks * 0.8) * pulse;
	ALBEDO = c * k * 1.6;
	ALPHA = clamp(k, 0.0, 1.0);
}
