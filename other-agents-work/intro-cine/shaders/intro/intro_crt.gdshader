shader_type canvas_item;
// Graphy 2 (Dec 16): CampusOS cold-open screen overlay (scanlines, vignette, faint flicker). Original.
uniform float t = 0.0;
void fragment() {
	vec2 uv = UV;
	float scan = 0.5 + 0.5 * sin(uv.y * 720.0 * 3.14159);
	float vig = smoothstep(0.95, 0.35, length(uv - 0.5));
	float flick = 0.02 * sin(t * 50.0);
	COLOR = vec4(0.0, 0.0, 0.0, clamp(0.18 * scan + (1.0 - vig) * 0.65 + flick, 0.0, 1.0));
}
