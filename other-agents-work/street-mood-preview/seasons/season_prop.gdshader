// Harbor End seasonal crowd props (Graphy 2, original). Godot 4.7 Forward+, realistic PBR, no toon / outline.
// One shader for every wardrobe prop, picked by 'pattern':
//   0 umbrella canopy  (taut nylon, rib-line shading, light bleeding through from the sky, rain beads when wet)
//   1 knit             (vertical rib knit + stitch rows in object space: beanies, scarves, pompoms)
//   2 lens             (dark glossy sunglass lens)
//   3 matte / nylon    (frames, caps, backpacks, straps, handles)
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_burley, specular_schlick_ggx;

uniform vec4 albedo : source_color = vec4(0.5, 0.5, 0.5, 1.0);
uniform vec4 stripe_color : source_color = vec4(0.9, 0.88, 0.82, 1.0);
uniform int pattern = 3;
uniform float roughness_val : hint_range(0.0, 1.0) = 0.7;
uniform float wetness : hint_range(0.0, 1.0) = 0.0;
uniform float stripes : hint_range(0.0, 1.0) = 0.0;   // knit colour bands (scarves / cuffs)
uniform float rib_count = 64.0;
uniform float translucency : hint_range(0.0, 1.0) = 0.35;

varying vec3 v_obj;
varying vec3 v_wp;

float hash12(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
float vnoise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash12(i), hash12(i + vec2(1.0, 0.0)), u.x), mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), u.x), u.y);
}
float fbm(vec2 p) { float a = 0.5; float s = 0.0; for (int i = 0; i < 4; i++) { s += a * vnoise(p); p = p * 2.03 + vec2(1.7, 9.2); a *= 0.5; } return s; }

void vertex() {
	v_obj = VERTEX;
	v_wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
	vec3 c = albedo.rgb;
	float r = roughness_val;
	float spec = 0.5;
	if (pattern == 0) {
		float ang = atan(v_obj.x, v_obj.z);
		float rib = abs(fract(ang / 6.28318 * 8.0) - 0.5) * 2.0;        // 1 at each rib, 0 mid-panel
		c *= 0.9 + 0.1 * smoothstep(0.75, 1.0, rib);
		c *= 0.96 + 0.06 * vnoise(v_obj.xz * 60.0);
		float beads = wetness * smoothstep(0.72, 0.9, vnoise(v_wp.xz * 90.0 + v_wp.y * 40.0));
		r = mix(r, 0.12, wetness * 0.6);
		r = mix(r, 0.04, beads);
		spec = mix(0.5, 0.65, beads);
		BACKLIGHT = c * translucency;
	} else if (pattern == 1) {
		float ang = atan(v_obj.x, v_obj.z);
		float ribv = sin(ang * rib_count);
		float row = sin(v_obj.y * 260.0 + ribv * 0.6);
		c *= 0.86 + 0.1 * ribv + 0.05 * row;
		if (stripes > 0.001) {
			float band = step(0.5, fract(v_obj.y * 11.0 + v_obj.z * 3.0));
			c = mix(c, stripe_color.rgb * (0.86 + 0.1 * ribv), band * stripes);
		}
		vec3 t = normalize(cross(NORMAL, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz) + vec3(1e-4));
		NORMAL = normalize(NORMAL + t * cos(ang * rib_count) * 0.35);
		r = 0.92;
		spec = 0.3;
	} else if (pattern == 2) {
		r = 0.05;
		spec = 0.8;
		METALLIC = 0.2;
	} else {
		c *= 0.94 + 0.08 * vnoise(v_obj.xy * 80.0 + v_obj.z * 40.0);
		r = mix(r, r * 0.6, wetness);
	}
	ALBEDO = c * (1.0 - 0.12 * wetness * float(pattern == 1 || pattern == 3));
	ROUGHNESS = r;
	SPECULAR = spec;
}
