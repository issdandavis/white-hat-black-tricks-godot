// Interior card shader (Graphy 2, original). Put the card on a quad 0.6-1.0 m behind the shop window pane.
// Unshaded (the card is already painted as "lit from inside"), edge falloff so it does not look like a flat poster,
// optional parallax: a small shift of the painting against the view direction so the room seems to have depth when you walk past.
shader_type spatial;
render_mode unshaded, cull_back;
uniform sampler2D card : source_color, filter_linear_mipmap, repeat_disable;
uniform float brightness : hint_range(0.0, 2.0) = 1.0;     // dim a little at midday, raise at night
uniform vec3 tint : source_color = vec3(1.0);
uniform float edge_dark : hint_range(0.0, 1.0) = 0.5;      // light falloff toward the frame
uniform float parallax : hint_range(0.0, 0.15) = 0.05;     // 0 = off
uniform float flicker_amount : hint_range(0.0, 0.2) = 0.0; // arcade / fluorescent shimmer
uniform float flicker_speed = 9.0;
void fragment() {
	vec3 world_view = (INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz;
	vec3 lv = normalize((inverse(MODEL_MATRIX) * vec4(world_view, 0.0)).xyz);
	vec2 uv = UV + vec2(-lv.x, lv.y) * parallax * vec2(1.0, 2.0) * 0.5;
	vec3 c = texture(card, clamp(uv, vec2(0.002), vec2(0.998))).rgb * tint * brightness;
	vec2 d = (UV - 0.5) * 2.0;
	float v = 1.0 - edge_dark * smoothstep(0.55, 1.3, length(d * vec2(1.0, 1.35)));
	float f = 1.0 + flicker_amount * sin(TIME * flicker_speed + UV.x * 6.0) * sin(TIME * 2.3);
	ALBEDO = c * v * f;
}
