// Shared realistic skin for the 3D leads (Jules, Mara, Theo, Gus). Graphy 2, Dec 11 2026. Original code.
// Burley diffuse + GGX spec at skin F0 (~2.8 %), screen-space skin SSS (sss_mode_skin) with warm tint,
// thin-area transmittance (ears, nose, fingers), tiling pore detail normal (RNM blend), region roughness
// (oily T-zone, drier cheeks, softer lips) from vertex-colour masks, optional freckles, subtle rim,
// and the old warm self-fill (keeps darker skin its own hue in shade).
// Cost: 5 texture reads; LITE drops SSS + transmittance (Medium/Low quality).
// (render_mode lives in hero_skin.gdshader / hero_skin_lite.gdshader)

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic;
uniform vec4 skin_tint : source_color = vec4(1.0);
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic;
uniform float normal_strength = 1.0;
uniform sampler2D rough_tex : hint_default_white, filter_linear_mipmap;
uniform float rough_mul = 1.0;
uniform float rough_min = 0.36;
uniform float rough_max = 0.72;
uniform sampler2D sss_tex : hint_default_black, filter_linear_mipmap;   // redness / thin mask (face only)
uniform bool has_sss_tex = false;
uniform sampler2D pore_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D micro_rough_tex : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform float pore_scale = 34.0;
uniform float pore_strength = 0.32;
uniform float sss_strength : hint_range(0.0, 1.0) = 0.42;
uniform vec4 sss_tint : source_color = vec4(0.90, 0.52, 0.42, 1.0);
uniform float skin_sat : hint_range(0.0, 1.5) = 0.86;   // pass 2: calms the albedo (warm light already saturates skin)
uniform float shade_sat = 0.8;                             // pass 2: saturation of the self-fill in shadow
uniform float transmit_depth = 0.09;
uniform float transmit_boost = 0.18;
uniform float specular_level : hint_range(0.0, 1.0) = 0.35;
uniform float rim_amount = 0.14;
uniform float rim_tint_amt = 0.8;
uniform float self_fill = 0.08;
uniform vec3 self_fill_color : source_color = vec3(1.0, 0.93, 0.87);
uniform bool use_regions = false;      // mesh carries COLOR masks: R T-zone, G cheek/nose flush, B thin (ears, nose, fingers), A freckle zone
uniform float tzone_oil = 0.16;        // roughness drop on the T-zone
uniform float cheek_flush = 0.07;      // albedo warmth on cheeks/nose
uniform float freckles = 0.0;          // 0 = none
uniform vec3 freckle_color : source_color = vec3(0.55, 0.32, 0.2);

// ---- Pass 3 (Dec 16): painted face detail (face surface only). detail RGBA = lips, blush, eye socket, stubble;
// paint RGBA = wrinkle/lip-line normal (RG), spots (B: freckles, moles, age spots), crease cavity (A)
uniform bool has_face_detail = false;
uniform sampler2D face_detail_tex : hint_default_black, filter_linear_mipmap_anisotropic;
uniform sampler2D face_paint_tex : hint_default_black, filter_linear_mipmap_anisotropic;
uniform vec3 lip_tint : source_color = vec3(0.86, 0.58, 0.58);   // multiplies albedo
uniform float lip_amt = 0.55;
uniform float lip_gloss = 0.16;                                   // roughness drop on the lips (natural sheen)
uniform vec3 blush_tint : source_color = vec3(1.0, 0.80, 0.78);
uniform float blush_amt = 0.30;
uniform vec3 socket_tint : source_color = vec3(0.80, 0.70, 0.72);
uniform float socket_amt = 0.30;
uniform vec3 stubble_color : source_color = vec3(0.16, 0.12, 0.10);
uniform float stubble_amt = 0.0;
uniform vec3 spot_tint : source_color = vec3(0.62, 0.42, 0.30);
uniform float spot_amt = 0.6;
uniform float wrinkle_strength = 1.0;
uniform float cavity_amt = 0.25;

float hash21(vec2 p) { p = fract(p * vec2(234.34, 435.345)); p += dot(p, p + 34.23); return fract(p.x * p.y); }

void fragment() {
	vec4 masks = use_regions ? COLOR : vec4(0.0, 0.0, 0.0, 0.0);
	vec3 alb = texture(albedo_tex, UV).rgb * skin_tint.rgb;
	alb = mix(vec3(dot(alb, vec3(0.2126, 0.7152, 0.0722))), alb, skin_sat);
	float thin = masks.b;
	if (has_sss_tex) {
		thin = max(thin, texture(sss_tex, UV).r);
	}
	// cheek/nose flush: push toward a warmer, slightly redder skin (keeps each character's own tone)
	alb = mix(alb, alb * vec3(1.08, 0.94, 0.92), clamp(masks.g * cheek_flush * 10.0, 0.0, 1.0) * 0.7);
	// freckles: small hashed spots in the freckle zone
	if (freckles > 0.0) {
		vec2 c = UV * 420.0;
		vec2 ci = floor(c);
		float h = hash21(ci);
		float d = length(fract(c) - vec2(0.2 + 0.6 * hash21(ci + 7.1), 0.2 + 0.6 * hash21(ci + 3.7)));
		float spot = step(0.78, h) * smoothstep(0.32, 0.12, d) * masks.a * freckles;
		alb = mix(alb, alb * freckle_color * 1.6, clamp(spot, 0.0, 0.6));
	}
	vec4 fd = vec4(0.0);
	vec4 fp = vec4(0.5, 0.5, 0.0, 0.0);
	if (has_face_detail) {
		fd = texture(face_detail_tex, UV);
		fp = texture(face_paint_tex, UV);
		alb = mix(alb, alb * blush_tint, fd.g * blush_amt);
		alb = mix(alb, alb * socket_tint, fd.b * socket_amt);
		alb = mix(alb, alb * lip_tint, fd.r * lip_amt);
		alb = mix(alb, alb * spot_tint, clamp(fp.b * spot_amt, 0.0, 0.85));
		alb = mix(alb, stubble_color, clamp(fd.a * stubble_amt, 0.0, 0.9));
		alb *= 1.0 - fp.a * cavity_amt;
	}
	ALBEDO = alb;
	// normals: base map + tiling pores (reoriented normal mapping); pores fade in thin/lip areas a little
	// (normal textures may be imported 2-channel: rebuild z from xy, as Godot's own NORMAL_MAP path does)
	vec3 n1 = vec3(texture(normal_tex, UV).xy * 2.0 - 1.0, 0.0);
	n1.xy *= normal_strength;
	n1.xy += (fp.rg * 2.0 - 1.0) * wrinkle_strength * float(has_face_detail);
	n1.z = sqrt(max(0.0, 1.0 - dot(n1.xy, n1.xy)));
	vec3 n2 = vec3(texture(pore_tex, UV * pore_scale).xy * 2.0 - 1.0, 0.0);
	n2.xy *= pore_strength * (1.0 - 0.5 * thin);
	n2.z = sqrt(max(0.0, 1.0 - dot(n2.xy, n2.xy)));
	n1.z += 1.0;
	n2.xy = -n2.xy;
	vec3 n = normalize(n1 * dot(n1, n2) / n1.z - n2);
	NORMAL_MAP = n * 0.5 + 0.5;
	// roughness: authored map, micro variation, oily T-zone
	float r = texture(rough_tex, UV).g * rough_mul;
	r += (texture(micro_rough_tex, UV * pore_scale).r - 0.5) * 0.18;
	r -= masks.r * tzone_oil;
	r -= fd.r * lip_gloss;                  // lips: soft natural sheen
	r += fd.a * stubble_amt * 0.12;         // stubble reads matte
	r += fp.a * 0.08;                       // creases hold less oil
	ROUGHNESS = clamp(r, rough_min, rough_max);
	METALLIC = 0.0;
	SPECULAR = specular_level;
	RIM = rim_amount;
	RIM_TINT = rim_tint_amt;
#ifndef LITE
	SSS_STRENGTH = sss_strength * (0.45 + 0.9 * thin);
	SSS_TRANSMITTANCE_COLOR = vec4(sss_tint.rgb, 1.0);
	SSS_TRANSMITTANCE_DEPTH = transmit_depth * (0.4 + 1.6 * thin);
	SSS_TRANSMITTANCE_BOOST = transmit_boost * thin;
#endif
	EMISSION = mix(vec3(dot(alb, vec3(0.2126, 0.7152, 0.0722))), alb, shade_sat) * self_fill_color * self_fill;
}
