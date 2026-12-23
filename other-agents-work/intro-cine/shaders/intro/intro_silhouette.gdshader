shader_type spatial;
render_mode unshaded, cull_back;
// Graphy 2 (Dec 16): dive-world avatar silhouette. Near-black body, green fresnel rim, slow scan bands.
uniform vec3 rim_col : source_color = vec3(0.3, 1.0, 0.6);
uniform float scan_t = 0.0;
varying vec3 wpos;
void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.6);
	float band = smoothstep(0.92, 1.0, sin(wpos.y * 24.0 - scan_t * 6.0)) * 0.35;
	ALBEDO = vec3(0.005, 0.012, 0.01) + rim_col * (f * 1.4 + band);
}
