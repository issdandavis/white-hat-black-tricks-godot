shader_type spatial;
// Tier 2 far pedestrians (55-140 m): one MultiMesh, one draw call (plus its shadow pass).
// The mesh is a ~100-tri person; legs and arms swing in the vertex shader from per-instance
// phase/cadence, so no skeleton, no AnimationPlayer and no CPU skinning (AC Unity's
// "low-res bulk" idea: ~11 bones there, 0 here). PBR shading, no toon ramp, no outline.
// UV.x = region (0 top, .33 pants, .66 skin, 1 hair/shoes), UV.y = limb (0 none, .25 leg L,
// .5 leg R, .75 arm L, 1 arm R). INSTANCE_CUSTOM = (phase 0-1, cadence Hz, swing amp rad, pants pick 0-1).
// COLOR = instance colour (jacket/top tint).
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

uniform float hip_y = 0.92;
uniform float shoulder_y = 1.42;
uniform float bob_m = 0.035;
uniform vec4 pants_a : source_color = vec4(0.13, 0.16, 0.24, 1.0);
uniform vec4 pants_b : source_color = vec4(0.36, 0.33, 0.27, 1.0);
uniform vec4 pants_c : source_color = vec4(0.12, 0.12, 0.13, 1.0);
uniform float wet_sheen = 0.25;

varying vec3 v_col;
varying float v_region;

float hash11(float n) { return fract(sin(n * 12.9898) * 43758.5453); }

void vertex() {
	float region = UV.x;
	float limb = UV.y;
	vec4 cd = INSTANCE_CUSTOM;
	float ph = cd.x * TAU + TIME * cd.y * TAU;
	float amp = cd.z;
	float sgn = 0.0;
	float pivot = hip_y;
	float k = 1.0;
	if (limb > 0.12 && limb < 0.37) { sgn = 1.0; }
	else if (limb >= 0.37 && limb < 0.62) { sgn = -1.0; }
	else if (limb >= 0.62 && limb < 0.87) { sgn = -1.0; pivot = shoulder_y; k = 0.65; }
	else if (limb >= 0.87) { sgn = 1.0; pivot = shoulder_y; k = 0.65; }
	float a = sin(ph) * amp * sgn * k;
	float ca = cos(a);
	float sa = sin(a);
	vec2 yz = VERTEX.yz - vec2(pivot, 0.0);
	VERTEX.yz = vec2(yz.x * ca - yz.y * sa, yz.x * sa + yz.y * ca) + vec2(pivot, 0.0);
	vec2 nyz = NORMAL.yz;
	NORMAL.yz = vec2(nyz.x * ca - nyz.y * sa, nyz.x * sa + nyz.y * ca);
	VERTEX.y += abs(sin(ph)) * bob_m * clamp(amp * 2.2, 0.0, 1.0);
	float id = float(INSTANCE_ID);
	vec3 skin_tones[4] = vec3[](vec3(0.62, 0.42, 0.31), vec3(0.83, 0.62, 0.5), vec3(0.42, 0.27, 0.19), vec3(0.9, 0.72, 0.6));
	vec3 hair_tones[4] = vec3[](vec3(0.05, 0.04, 0.035), vec3(0.22, 0.13, 0.07), vec3(0.55, 0.42, 0.25), vec3(0.6, 0.6, 0.58));
	vec3 pants = cd.w < 0.4 ? pants_a.rgb : (cd.w < 0.75 ? pants_b.rgb : pants_c.rgb);
	if (region < 0.2) { v_col = COLOR.rgb; }
	else if (region < 0.45) { v_col = pants; }
	else if (region < 0.8) { v_col = skin_tones[int(hash11(id) * 3.99)]; }
	else { v_col = hair_tones[int(hash11(id + 7.0) * 3.99)]; }
	v_region = region;
}

void fragment() {
	ALBEDO = v_col;
	ROUGHNESS = v_region < 0.2 ? 0.62 - wet_sheen * 0.3 : 0.8;
	SPECULAR = 0.45;
}
