// SAO "Cardinal System" materialize / shatter for placed live-build structures. MIT, original.
// progress 0 -> 1: the piece appears as a glowing cyan wireframe + polygon lattice, then solid geometry sweeps up
// from the base through a bright light band (jagged 0.5 m polygon front). dissolve = 1 runs it backwards from the
// bottom up (the piece peels away upward while PBFx throws cyan shards). At progress 1 it is an ordinary lit
// surface with a faint cyan panel trim (the "system object" look). Per-instance values = instance uniforms, so all
// pieces share one material.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform vec4 albedo : source_color = vec4(0.66, 0.74, 0.80, 1.0);
uniform vec4 glow_color : source_color = vec4(0.361, 0.882, 0.902, 1.0);
uniform float roughness : hint_range(0.0, 1.0) = 0.78;
uniform float trim_width = 0.06;
uniform float trim_strength = 0.28;
uniform float panel_size = 1.0;
uniform float band_width = 0.10;

instance uniform float progress = 1.0;
instance uniform float dissolve = 0.0;
instance uniform float y_min = 0.0;
instance uniform float y_max = 4.0;
instance uniform vec4 tint : source_color = vec4(1.0);

varying vec3 wpos;

float hash13(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float h = clamp((wpos.y - y_min) / max(y_max - y_min, 0.01), 0.0, 1.0);
	vec2 d = min(UV, 1.0 - UV) * max(UV2, vec2(0.001));
	float edge = 1.0 - smoothstep(trim_width * 0.5, trim_width, min(d.x, d.y));
	vec3 g = abs(fract(wpos / panel_size + 0.5) - 0.5) * panel_size;
	float lat = 1.0 - smoothstep(0.012, 0.03, min(min(g.x, g.y), g.z));
	float cell = hash13(floor(wpos * 2.0) + 7.0);
	float r = h + (cell - 0.5) * 0.16;
	float solid;
	float band;
	if (dissolve > 0.5) {
		float th = 1.0 - progress * 1.3 + 0.15;        // threshold rises: bottom goes first
		solid = step(th, r);
		band = 1.0 - smoothstep(0.0, band_width, abs(r - th));
	} else {
		float front = progress * 1.3 - 0.15;           // front rises from the base
		solid = step(r, front);
		band = 1.0 - smoothstep(0.0, band_width, abs(r - front));
	}
	if (progress >= 0.999 && dissolve < 0.5) {
		solid = 1.0;
		band = 0.0;
	}
	float wire = max(edge, lat * 0.7) * step(0.02, progress);
	if (solid < 0.5) {
		if (wire < 0.35 && band < 0.05) {
			discard;
		}
		ALBEDO = vec3(0.0);
		ROUGHNESS = 1.0;
		EMISSION = glow_color.rgb * (wire * 2.2 + band * 3.5);
	} else {
		ALBEDO = albedo.rgb * tint.rgb;
		ROUGHNESS = roughness;
		EMISSION = glow_color.rgb * (edge * trim_strength + band * 3.0);
	}
}
