shader_type canvas_item;

uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform float much = 0.0;
uniform vec4 tint : source_color = vec4(0.10, 0.165, 0.19, 1.0);

void fragment() {
	float wide = much * 0.055 / SCREEN_PIXEL_SIZE.x;
	float lod = max(0.0, log2(max(wide, 1.0)) - 1.6);
	vec3 sum = vec3(0.0);
	for (int i = 0; i < 20; i++) {
		float r = sqrt((float(i) + 0.5) / 20.0) * wide;
		float a = float(i) * 2.39996;
		sum += textureLod(screen, SCREEN_UV + vec2(cos(a), sin(a)) * r * SCREEN_PIXEL_SIZE, lod).rgb;
	}
	COLOR = vec4(mix(sum / 20.0, tint.rgb, 0.45 * much), 1.0);
}
