shader_type spatial;
render_mode cull_disabled, alpha_to_coverage;
uniform sampler2D strands : source_color, repeat_enable, filter_linear_mipmap;
uniform float rough = 0.8;

void fragment() {
	if (determinant(mat3(MODEL_MATRIX)) < 0.0) {
		NORMAL = -NORMAL;
	}
	vec4 lock = texture(strands, UV);
	ALBEDO = lock.rgb;
	ROUGHNESS = rough;
	ALPHA = lock.a;
	ALPHA_SCISSOR_THRESHOLD = 0.35;
	ALPHA_ANTIALIASING_EDGE = 0.3;
	ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(strands, 0));
}
