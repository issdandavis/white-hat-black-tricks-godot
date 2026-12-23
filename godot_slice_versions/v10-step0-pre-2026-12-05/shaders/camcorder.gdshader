shader_type canvas_item;
// v6 photo mode "Old Camcorder" grade: soft blur, scanlines, a little colour bleed,
// vignette, tape noise and a REC/date stamp drawn as blocks. Ours.
uniform sampler2D screen_tex : hint_screen_texture, filter_linear;

float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

void fragment() {
	vec2 uv = SCREEN_UV;
	float wob = sin(uv.y * 40.0 + TIME * 3.0) * 0.0006;
	vec3 c;
	c.r = texture(screen_tex, uv + vec2(0.0018 + wob, 0.0)).r;
	c.g = texture(screen_tex, uv + vec2(wob, 0.0)).g;
	c.b = texture(screen_tex, uv - vec2(0.0018 - wob, 0.0)).b;
	c = mix(c, texture(screen_tex, uv + vec2(0.002, 0.001)).rgb, 0.35);
	c *= 0.92 + 0.08 * sin(uv.y * 900.0);
	c += (hash(uv * vec2(640.0, 360.0) + TIME) - 0.5) * 0.06;
	vec2 v = uv - 0.5;
	c *= 1.0 - dot(v, v) * 0.9;
	c = mix(c, c * vec3(1.06, 1.0, 0.9), 0.6);
	// REC dot, top right
	float rec = step(length((uv - vec2(0.925, 0.12)) * vec2(16.0 / 9.0, 1.0)), 0.012) * step(0.5, fract(TIME * 0.8));
	c = mix(c, vec3(1.0, 0.15, 0.1), rec);
	COLOR = vec4(c, 1.0);
}
