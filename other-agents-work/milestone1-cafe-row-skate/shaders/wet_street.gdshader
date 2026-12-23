shader_type spatial;
render_mode cull_back;

// Harbor End wet street / sidewalk: CC0 asphalt or concrete with rain puddles that mirror the sky.
uniform sampler2D albedo_tex : source_color, repeat_enable;
uniform sampler2D normal_tex : hint_normal, repeat_enable;
uniform sampler2D rough_tex : hint_default_white, repeat_enable;
uniform float uv_scale = 0.25;
uniform vec4 tint : source_color = vec4(1.0);
uniform float wetness = 0.65;
uniform float puddle_amount = 0.55;
uniform float normal_strength = 0.7;

varying vec3 wpos;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), u.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), u.x), u.y);
}
float fbm(vec2 p) {
	float v = 0.0; float a = 0.5;
	for (int i = 0; i < 4; i++) { v += a * noise(p); p *= 2.03; a *= 0.5; }
	return v;
}

void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	vec2 uv = wpos.xz * uv_scale;
	vec3 alb = texture(albedo_tex, uv).rgb * tint.rgb;
	float rough = texture(rough_tex, uv).r;
	float n = fbm(wpos.xz * 0.35 + vec2(3.1, 7.7));
	float puddle = smoothstep(1.0 - puddle_amount * 0.5, 1.0 - puddle_amount * 0.5 + 0.12, n) * wetness;
	alb *= mix(1.0, 0.62, wetness * 0.7);          // damp surfaces darken
	alb *= mix(1.0, 0.8, puddle);
	ALBEDO = alb;
	ROUGHNESS = mix(rough * mix(1.0, 0.55, wetness), 0.04, puddle);
	SPECULAR = mix(0.5, 0.8, puddle);
	vec3 nrm = texture(normal_tex, uv).rgb;
	NORMAL_MAP = mix(nrm, vec3(0.5, 0.5, 1.0), puddle);
	NORMAL_MAP_DEPTH = normal_strength * (1.0 - puddle);
}
