shader_type spatial;
// Pass 3 hair shell / bun variant (single-sided, solid). Body: hero_hair.gdshaderinc
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_lambert_wrap;
#include "res://shaders/hero_hair.gdshaderinc"
