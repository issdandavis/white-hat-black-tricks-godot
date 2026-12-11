// Wet road for Harbor End (proposed by Graphy 2, not applied).
// One material for dry -> rainy streets. World-space UVs, so road meshes need no UV work.
// Textures: art-work/city/textures_2k/asphalt_02/ (CC0 Poly Haven) and asphalt_02_wet/puddle_mask (ours).
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rough_tex : hint_roughness_g, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ao_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D puddle_mask : filter_linear_mipmap, repeat_enable;   // white = low spot that fills first
uniform float tile_m = 4.0;            // metres per texture repeat (asphalt_02 is about 4 m)
uniform float puddle_tile_m = 9.0;     // puddles repeat slower than the grain, so the tiling hides
uniform float wetness : hint_range(0.0, 1.0) = 0.0;   // 0 dry, 0.5 damp, 1 after heavy rain (weather drives it)
uniform float puddle_level : hint_range(0.0, 1.0) = 0.6;  // how much of the low spots hold water
uniform float rain_ripples : hint_range(0.0, 1.0) = 0.0;
uniform vec3 tint : source_color = vec3(1.0);

varying vec3 wpos;
void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

// cheap ripple rings for falling rain
vec2 ripple(vec2 p, float t) {
	vec2 cell = floor(p); vec2 f = fract(p) - 0.5;
	float h = fract(sin(dot(cell, vec2(12.9898, 78.233))) * 43758.5453);
	float age = fract(t * 0.9 + h);
	float r = length(f);
	float ring = sin((r - age * 0.5) * 60.0) * smoothstep(0.5, 0.0, r) * (1.0 - age);
	return normalize(f + 1e-4) * ring * 0.25;
}

void fragment() {
	vec2 uv = wpos.xz / tile_m;
	vec3 base = texture(albedo_tex, uv).rgb * tint;
	float rough = texture(rough_tex, uv).g;
	vec3 n = texture(normal_tex, uv).rgb;
	float ao = texture(ao_tex, uv).r;
	float pm = texture(puddle_mask, wpos.xz / puddle_tile_m).r;
	float puddle = smoothstep(1.0 - puddle_level, 1.0 - puddle_level + 0.08, pm) * smoothstep(0.55, 1.0, wetness);
	float wet = max(wetness, puddle);
	// porous surfaces darken when wet; water on top is a flat mirror
	ALBEDO = base * mix(1.0, 0.55, wet) * mix(1.0, 0.85, puddle);
	ROUGHNESS = mix(mix(rough, rough * 0.35, wet), 0.03, puddle);
	vec3 flat_n = vec3(0.5, 0.5, 1.0);
	if (rain_ripples > 0.0) {
		vec2 rp = ripple(wpos.xz * 3.0, TIME) * rain_ripples * wet;
		flat_n.xy += rp;
	}
	NORMAL_MAP = mix(n, flat_n, puddle);
	NORMAL_MAP_DEPTH = mix(1.0, 0.2, wet);
	AO = ao;
	SPECULAR = mix(0.5, 0.65, wet);
}
