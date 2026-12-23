shader_type spatial;
// Pass 3 hair cards variant (double-sided). Body: hero_hair.gdshaderinc
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_lambert_wrap;
#define CARDS
#include "res://shaders/hero_hair.gdshaderinc"
