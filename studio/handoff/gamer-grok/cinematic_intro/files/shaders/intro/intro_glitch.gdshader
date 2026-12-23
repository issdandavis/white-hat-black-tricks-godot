shader_type canvas_item;
// Graphy 2 (Dec 16): full-screen glitch for the intro (dive-world tease, cut in/out). Original.
uniform sampler2D screen : hint_screen_texture, filter_linear_mipmap;
uniform float amount : hint_range(0.0, 1.0) = 0.0;
uniform float t = 0.0;
uniform vec3 tint : source_color = vec3(0.3, 1.0, 0.55);
float h(float n) { return fract(sin(n * 91.345) * 47453.21); }
void fragment() {
	vec2 uv = SCREEN_UV;
	float a = amount;
	float row = floor(uv.y * 28.0);
	float jitter = (h(row + floor(t * 24.0)) - 0.5) * step(1.0 - a * 0.7, h(row * 3.1 + floor(t * 12.0)));
	uv.x += jitter * 0.12 * a;
	float split = 0.012 * a;
	vec3 c;
	c.r = texture(screen, uv + vec2(split, 0.0)).r;
	c.g = texture(screen, uv).g;
	c.b = texture(screen, uv - vec2(split, 0.0)).b;
	float scan = 0.9 + 0.1 * sin(SCREEN_UV.y * 720.0 * 1.6);
	float block = step(0.985 - a * 0.08, h(floor(uv.x * 18.0) + floor(uv.y * 10.0) * 17.0 + floor(t * 10.0)));
	c = mix(c, tint * (0.6 + 0.4 * h(row)), block * a);
	c = mix(c, c * vec3(0.55, 1.15, 0.75), a * 0.5) * mix(1.0, scan, a);
	COLOR = vec4(c, a > 0.001 ? 1.0 : 0.0);
}
