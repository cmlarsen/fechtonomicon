shader_type spatial;
render_mode cull_disabled;
uniform vec3 dye : source_color = vec3(1.0);
uniform sampler2D weave : source_color, hint_default_white, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D bumps : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float repeat = 5.0;
uniform float brighten = 1.0;
uniform float rough = 0.85;
uniform float metal = 0.0;
uniform float slack = 0.0;
uniform int pressing = 0;
uniform vec4 press[16];

void vertex() {
	float deep = 0.0;
	vec3 lean = vec3(0.0);
	for (int i = 0; i < pressing; i++) {
		vec3 a = press[i * 2].xyz;
		vec3 along = press[i * 2 + 1].xyz - a;
		float r = press[i * 2].w + slack;
		vec3 d = VERTEX - a - along * clamp(dot(VERTEX - a, along) / max(dot(along, along), 1e-6), 0.0, 1.0);
		float over = dot(d, NORMAL);
		vec3 aside = d - NORMAL * over;
		float wide = length(aside);
		float curve = sqrt(max(r * r - wide * wide, 0.0));
		float push = (over + (wide < 0.7071 * r ? curve : 1.4142 * r - wide)) * (1.0 - smoothstep(0.09, 0.13, over)) * (1.0 - smoothstep(1.3 * r, 1.3 * r + 0.05, wide));
		if (push > deep) {
			deep = push;
			lean = aside / max(wide, 1e-5) * (wide < 0.7071 * r ? wide / max(curve, 1e-5) : 1.0);
		}
	}
	deep *= 1.0 - UV2.x;
	VERTEX -= NORMAL * deep;
	NORMAL = normalize(NORMAL - lean * smoothstep(0.0, 0.01, deep));
}

void fragment() {
	if (determinant(mat3(MODEL_MATRIX)) < 0.0) {
		NORMAL = -NORMAL;
	}
	ALBEDO = texture(weave, UV * repeat).rgb * dye * brighten;
	NORMAL_MAP = texture(bumps, UV * repeat).rgb;
	ROUGHNESS = rough;
	METALLIC = metal;
}
