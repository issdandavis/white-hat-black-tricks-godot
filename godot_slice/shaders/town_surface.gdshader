// Harbor End surface shader (v5, original). One texture sample per map using
// "dominant axis" projection (cheaper than full triplanar: 1 sample instead of
// 3), works on meshes without UVs/tangents (our procedural kit meshes).
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D rough_tex : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform vec4 tint : source_color = vec4(1.0);
uniform float tile_m = 3.0;            // metres per texture tile
uniform bool use_vertex_color = false;
uniform bool local_space = false;      // moving things (people) use object space
uniform float normal_strength = 0.8;
uniform float roughness_mul = 1.0;     // DayNight lowers this at night on asphalt (wet look)
uniform float rim_amount = 0.0;
// v6 art direction: break up tiling with a large, soft tone variation (like
// sun-fade and weathering on real walls), and a slight warm/cool split by
// facing (up-facing surfaces sun-bleached, down-facing a touch cooler).
uniform float macro_var = 0.14;
uniform float macro_m = 23.0;          // metres per macro blotch
uniform float face_tone = 0.05;
// v6 F3 (cheap): wet streets. 0 dry .. 1 after heavy rain. Set with
// RenderingServer.global_shader_parameter_set("town_wetness", w) (photo mode Rain Night uses it).
global uniform float town_wetness;

varying vec3 p_proj;

float h21(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vn(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y);
}
varying vec3 n_proj;

void vertex() {
	if (local_space) {
		p_proj = VERTEX;
		n_proj = NORMAL;
	} else {
		p_proj = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		n_proj = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	}
}

void fragment() {
	vec3 an = abs(n_proj);
	vec2 uv;
	vec3 t;
	vec3 b;
	if (an.y >= an.x && an.y >= an.z) {
		uv = p_proj.xz; t = vec3(1.0, 0.0, 0.0); b = vec3(0.0, 0.0, 1.0);
	} else if (an.x >= an.z) {
		uv = vec2(p_proj.z, -p_proj.y); t = vec3(0.0, 0.0, 1.0); b = vec3(0.0, -1.0, 0.0);
	} else {
		uv = vec2(p_proj.x, -p_proj.y); t = vec3(1.0, 0.0, 0.0); b = vec3(0.0, -1.0, 0.0);
	}
	uv /= tile_m;
	vec3 alb = texture(albedo_tex, uv).rgb * tint.rgb;
	if (macro_var > 0.0 && !local_space) {
		// two octaves of soft value noise in metres: big weathering blotches
		vec2 mp = uv * tile_m / macro_m;
		float v = (vn(mp) * 0.65 + vn(mp * 2.7 + 13.1) * 0.35) * 2.0 - 1.0;
		alb *= 1.0 + macro_var * v;
		alb = mix(alb, alb * vec3(1.04, 1.0, 0.94), macro_var * max(v, 0.0));   // faded patches go warm
	}
	alb *= 1.0 + face_tone * n_proj.y;
	alb = mix(alb, alb * vec3(0.97, 0.99, 1.04), face_tone * max(-n_proj.y, 0.0) * 4.0);
	if (use_vertex_color) {
		alb *= COLOR.rgb;
	}
	float wet = 0.0;
	float puddle = 0.0;
	if (town_wetness > 0.001 && !local_space) {
		// Coastal post-shower wet asphalt & organic puddles (mirror reflections of sky, lanterns & buildings)
		float up = smoothstep(0.72, 0.96, n_proj.y);
		float pm = vn(p_proj.xz / 4.2) * 0.60 + vn(p_proj.xz / 1.55 + 7.3) * 0.28 + vn(p_proj.xz / 0.65 - 3.1) * 0.12;
		float rim = smoothstep(0.50, 0.61, pm) * smoothstep(0.30, 0.85, town_wetness) * up;
		puddle = smoothstep(0.57, 0.64, pm) * smoothstep(0.38, 0.92, town_wetness) * up;
		wet = max(town_wetness * mix(0.35, 0.92, up), max(rim * 0.85, puddle));
		alb *= mix(1.0, 0.54, wet) * mix(1.0, 0.82, puddle);
	}
	ALBEDO = alb;
	float rgh = clamp(texture(rough_tex, uv).r * roughness_mul, 0.04, 1.0);
	ROUGHNESS = mix(mix(rgh, rgh * 0.30, wet), 0.025, puddle);
	SPECULAR = mix(0.5, 0.95, max(puddle, wet * 0.55));
	CLEARCOAT = mix(0.0, 0.88, max(puddle, wet * 0.45));
	CLEARCOAT_ROUGHNESS = mix(0.28, 0.025, puddle);
	vec3 nm = texture(normal_tex, uv).rgb * 2.0 - 1.0;
	nm.xy *= normal_strength * (1.0 - 0.94 * puddle);
	vec3 nw = normalize(t * nm.x + b * nm.y + n_proj * nm.z);
	if (local_space) {
		nw = normalize((MODEL_MATRIX * vec4(nw, 0.0)).xyz);
	}
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	if (rim_amount > 0.0) {
		RIM = rim_amount;
		RIM_TINT = 0.5;
	}
}
