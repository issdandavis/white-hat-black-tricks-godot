// SAO-style holographic placement ghost (White Hat, Black Tricks live building). MIT, original.
// Valid = translucent ice-cyan (#5CE1E6) fill + crisp face-edge wireframe + 1 m lattice + rising scanlines +
// Fresnel rim glow. Blocked = pulsing crimson/amber. Face edges use UV (0..1 per face) and UV2 (face size in m),
// which PBPieces writes on structure meshes; props (kit .glb) set use_face_edges = false and rely on rim + lattice.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;

uniform vec4 valid_color : source_color = vec4(0.361, 0.882, 0.902, 1.0);
uniform vec4 blocked_color : source_color = vec4(0.910, 0.160, 0.240, 1.0);
uniform vec4 amber_color : source_color = vec4(1.000, 0.640, 0.180, 1.0);
uniform float blocked : hint_range(0.0, 1.0) = 0.0;
uniform bool use_face_edges = true;
uniform float fill_alpha : hint_range(0.0, 1.0) = 0.14;
uniform float line_width = 0.05;
uniform float lattice_size = 1.0;
uniform float scan_density = 7.0;
uniform float scan_speed = 0.9;
uniform float rim_power = 2.2;

varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float pulse = 0.5 + 0.5 * sin(TIME * 7.5);
	vec3 bad = mix(blocked_color.rgb, amber_color.rgb, pulse * 0.65);
	vec3 col = mix(valid_color.rgb, bad, blocked);
	float edge = 0.0;
	if (use_face_edges) {
		vec2 d = min(UV, 1.0 - UV) * max(UV2, vec2(0.001));
		edge = 1.0 - smoothstep(line_width * 0.55, line_width, min(d.x, d.y));
	}
	vec3 g = abs(fract(wpos / lattice_size + 0.5) - 0.5) * lattice_size;
	float lat = 1.0 - smoothstep(0.008, 0.022, min(min(g.x, g.y), g.z));
	float scan = smoothstep(0.82, 1.0, sin(wpos.y * scan_density * 6.2831 - TIME * scan_speed * 6.2831));
	float rim = pow(1.0 - clamp(abs(dot(normalize(NORMAL), normalize(VIEW))), 0.0, 1.0), rim_power);
	float a = fill_alpha + edge * 0.9 + lat * 0.16 + scan * 0.10 + rim * 0.5;
	a *= mix(1.0, 0.7 + 0.6 * pulse, blocked);
	ALBEDO = col * (1.0 + edge * 1.8 + rim * 0.9 + scan * 0.4);
	ALPHA = clamp(a, 0.0, 1.0);
}
