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

varying vec3 p_proj;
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
	if (use_vertex_color) {
		alb *= COLOR.rgb;
	}
	ALBEDO = alb;
	ROUGHNESS = clamp(texture(rough_tex, uv).r * roughness_mul, 0.04, 1.0);
	vec3 nm = texture(normal_tex, uv).rgb * 2.0 - 1.0;
	nm.xy *= normal_strength;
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
