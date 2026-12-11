// News / arcade screen (Graphy 2 World Graphics Kit, ours; Dec 10).
// mode 0 = HARBOR NEWS 7 broadcast: static frame (panel) + scrolling ticker in the bottom lane + blinking LIVE bug.
// mode 1 = arcade attract (Dead Drop: Daybreak): slight CRT barrel, sweeping scan bar, blinking INSERT COIN line.
// Both: scanlines, faint flicker, emissive (lights the room through glow + the small OmniLight the setpiece adds).
// UV 0..1 over the screen card, v = 0 at the top (glTF convention). Cheap: 2 texture taps, no loops.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

uniform sampler2D panel : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D ticker : source_color, filter_linear_mipmap, repeat_enable;
uniform int mode = 0;
uniform float energy = 1.6;
uniform float ticker_speed = 0.045;          // ticker-texture widths per second
uniform float ticker_v0 = 0.868;             // top of the ticker lane in panel UV
uniform float ticker_aspect = 0.42;          // (lane width/height) / (ticker width/height) = (1024/76)/(2048/64)
uniform vec4 live_rect = vec4(0.855, 0.038, 0.977, 0.101);   // LIVE bug (u0, v0, u1, v1)
uniform float scanline_strength = 0.18;
uniform float flicker = 0.035;
uniform float power : hint_range(0.0, 1.0) = 1.0;            // 0 = screen off (dark glass)
uniform float time_offset = 0.0;                             // de-sync several screens

float hash(float n) { return fract(sin(n) * 43758.5453); }

void fragment() {
	float t = TIME + time_offset;
	vec2 uv = UV;
	vec3 col;
	if (mode == 1) {
		vec2 c = uv - 0.5;
		uv = 0.5 + c * (1.0 + 0.08 * dot(c, c));                  // CRT barrel
		col = texture(panel, uv).rgb;
		float sweep = fract(t * 0.23);
		col += vec3(0.25, 0.9, 0.8) * smoothstep(0.035, 0.0, abs(uv.y - sweep)) * 0.35;
		if (uv.y > 0.86) col *= 0.35 + 0.65 * step(0.5, fract(t * 0.9));   // INSERT COIN blink
		float edge = smoothstep(0.0, 0.03, uv.x) * smoothstep(1.0, 0.97, uv.x) * smoothstep(0.0, 0.03, uv.y) * smoothstep(1.0, 0.97, uv.y);
		col *= edge;
	} else {
		col = texture(panel, uv).rgb;
		if (uv.y > ticker_v0) {
			float tv = (uv.y - ticker_v0) / (1.0 - ticker_v0);
			col = texture(ticker, vec2(uv.x * ticker_aspect + t * ticker_speed, tv)).rgb;
		}
		bool in_live = uv.x > live_rect.x && uv.x < live_rect.z && uv.y > live_rect.y && uv.y < live_rect.w;
		if (in_live) col *= 0.45 + 0.55 * step(0.35, fract(t * 0.8));
	}
	float scan = 1.0 - scanline_strength * (0.5 + 0.5 * sin(UV.y * 900.0));
	float fl = 1.0 - flicker * hash(floor(t * 24.0));
	vec3 lit = col * scan * fl * power;
	ALBEDO = vec3(0.012);
	ROUGHNESS = 0.12;
	SPECULAR = 0.5;
	EMISSION = lit * energy;
}
