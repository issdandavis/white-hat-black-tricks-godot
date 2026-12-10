// glint.gdshader: readable route / climb affordance sparkles (Graphy 2 World Graphics Kit, ours). Godot 4.7 Forward+.
// Per-instance COLOR = gold #FFCC40 (route) or coral #FF3D6B (climb/ride); INSTANCE_CUSTOM.x = phase, .y = kind (0 route, 1 climb).
// Spins, bobs and pulses; bright enough to bloom a little; fades in near the camera and out with distance.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_opaque, cull_disabled, shadows_disabled;

uniform float intensity = 2.4;
uniform float pulse_speed = 2.2;
uniform float spin_speed = 1.4;
uniform float bob_m = 0.12;
uniform float near_fade = 3.0;
uniform float far_start = 70.0;
uniform float far_end = 130.0;

varying float v_fade;
varying float v_pulse;

void vertex() {
	float ph = INSTANCE_CUSTOM.x * 6.2831;
	float a = TIME * spin_speed + ph;
	mat2 r = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a)));
	VERTEX.xz = r * VERTEX.xz;
	VERTEX.y += sin(TIME * 1.7 + ph) * bob_m;
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float d = length(wp - CAMERA_POSITION_WORLD);
	v_fade = smoothstep(near_fade * 0.5, near_fade, d) * (1.0 - smoothstep(far_start, far_end, d));
	v_pulse = 0.65 + 0.35 * sin(TIME * pulse_speed + ph * 2.0);
	// a climb glint pulses faster and harder (reads as "interact")
	v_pulse = mix(v_pulse, 0.55 + 0.45 * sin(TIME * pulse_speed * 1.8 + ph), INSTANCE_CUSTOM.y);
}

void fragment() {
	vec3 c = COLOR.rgb;
	// facet shading from the face normal so the diamond reads as a gem, not a flat sticker
	float facet = 0.75 + 0.25 * abs(dot(normalize(NORMAL), vec3(0.0, 0.0, 1.0)));
	ALBEDO = c * intensity * v_pulse * facet;
	if (v_fade < 0.02) { discard; }
	// dithered fade keeps it opaque-pass cheap (no sorting)
	float dither = fract(sin(dot(FRAGCOORD.xy, vec2(12.9898, 78.233))) * 43758.5453);
	if (dither > v_fade) { discard; }
}
