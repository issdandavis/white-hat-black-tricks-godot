// Lampwell Threshold sky (Graphy 2, ours). Still gradient + a few steady "lamp-stars" (distant hanging lamps), no clouds,
// no moon. Fixed false sun disc. CORE_LOOP_VISUAL_NOTES.md 2.4. Drop on a Sky in the Dive WorldEnvironment.
shader_type sky;
uniform vec3 zenith : source_color = vec3(0.227, 0.353, 0.384);    // #3A5A62
uniform vec3 mid_col : source_color = vec3(0.478, 0.541, 0.471);   // #7A8A78
uniform vec3 horizon : source_color = vec3(0.910, 0.839, 0.627);   // #E8D6A0
uniform vec3 below : source_color = vec3(0.102, 0.235, 0.251);     // #1A3C40 (matches fog)
uniform float band_width = 0.10;          // electrum horizon band height (in sin(elevation))
uniform float star_density = 0.0016;
uniform float star_energy = 2.2;
uniform float vault_seams = 0.035;        // faint vault ribs, very low contrast; 0 to hide
float h21(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void sky() {
	vec3 d = EYEDIR; float e = d.y;
	vec3 c;
	if (e < 0.0) c = mix(horizon * 0.55, below, smoothstep(0.0, 0.25, -e));
	else {
		c = mix(horizon, mid_col, smoothstep(0.0, band_width, e));
		c = mix(c, zenith, smoothstep(band_width, 0.75, e));
		// lamp-stars: steady warm points, denser near the horizon so they read as far lamps
		vec2 g = vec2(atan(d.x, d.z) * 60.0, e * 60.0); vec2 cell = floor(g); vec2 f = fract(g) - 0.5;
		float r = h21(cell);
		if (r < star_density * 60.0 * (1.2 - e)) {
			float s = smoothstep(0.08, 0.0, length(f)); c += vec3(0.94, 0.85, 0.62) * s * star_energy * (1.0 - e);
		}
		// vault ribs (great circles every 30 deg of azimuth)
		float az = atan(d.x, d.z) / 6.2831853 * 12.0; float rib = smoothstep(0.02, 0.0, abs(fract(az) - 0.5) - 0.48);
		c = mix(c, c * 0.92, rib * vault_seams * 10.0 * smoothstep(0.15, 0.6, e));
	}
	// false sun disc + soft halo (LIGHT0 = the Dive DirectionalLight3D)
	if (LIGHT0_ENABLED) {
		float sd = dot(d, LIGHT0_DIRECTION);
		c += LIGHT0_COLOR * LIGHT0_ENERGY * (smoothstep(0.9994, 0.9997, sd) * 6.0 + pow(max(sd, 0.0), 64.0) * 0.35);
	}
	COLOR = c;
}
