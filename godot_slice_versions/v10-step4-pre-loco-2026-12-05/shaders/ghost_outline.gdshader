// Graphy 2 "planned part" look: gold #FFCC40 glowing outline, soft pulse (not flashing). Own shader, no third-party code.
shader_type spatial;
render_mode unshaded, blend_add, cull_back, depth_draw_never;
uniform vec4 glow_color : source_color = vec4(1.0, 0.8, 0.25, 1.0);
uniform float pulse_speed = 1.4;     // radians/sec, about 4.5 s per breath
uniform float edge_power = 2.2;
uniform float base_glow = 0.05;      // faint body so the whole part reads as a ghost
void fragment() {
	float fres = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), edge_power);
	float pulse = 0.78 + 0.22 * sin(TIME * pulse_speed);
	ALBEDO = glow_color.rgb * (fres * 1.3 + base_glow) * pulse;
	ALPHA = 1.0;
}
