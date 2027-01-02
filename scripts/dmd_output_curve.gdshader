// DMD output curve (2026-12-28) — applied to the whole picture right before GMC captures it and
// sends it to MPF -> PIN2DMD (it sits on a full-screen ColorRect at z 4096 in slides/dmd_window.tscn).
//
// Why: MPF's pin2dmd platform runs every channel through a gamma ~2.5 table and keeps 6 bits
// (0..63). Input values 8..53 all become level 1, 54..70 level 2, 128 only level 11 of 63: dark
// and mid tones lose their differences on the panel. `lift` raises them before that table:
//     out = in ^ (1 / lift)      (lift 1.0 = unchanged, 2.5 = the panel ends up ~linear)
// `saturation` then pushes colours away from (> 1) or towards (< 1) grey.
// Chosen by eye on the real panel with scripts/dmd_calibration.gd.
shader_type canvas_item;

uniform sampler2D SCREEN_TEXTURE : hint_screen_texture, filter_nearest;
uniform float lift = 1.0;
uniform float saturation = 1.0;

void fragment() {
	vec3 c = texture(SCREEN_TEXTURE, SCREEN_UV).rgb;
	c = pow(max(c, vec3(0.0)), vec3(1.0 / lift));
	float luma = dot(c, vec3(0.299, 0.587, 0.114));
	c = clamp(mix(vec3(luma), c, saturation), 0.0, 1.0);
	COLOR = vec4(c, 1.0);
}
