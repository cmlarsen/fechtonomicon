shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
uniform vec2 pool = vec2(0.0);
uniform float rad = 3.6;
varying vec3 wp;

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float h(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

void fragment() {
	vec2 q = wp.xz / 0.6;
	vec2 c = floor(q);
	vec2 f = fract(q);
	float r = h(c);
	vec3 a = r < 0.45 ? vec3(0.092, 0.158, 0.150) : (r < 0.75 ? vec3(0.072, 0.128, 0.138) : vec3(0.108, 0.152, 0.118));
	a *= 0.9 + 0.2 * h(c + 7.0);
	float px = length(fwidth(q)) * 0.6;
	float g = min(min(f.x, 1.0 - f.x), min(f.y, 1.0 - f.y));
	a = mix(a, vec3(0.014, 0.036, 0.044), (1.0 - smoothstep(0.009, 0.009 + px, g)) * 0.85);
	a *= mix(1.28, 0.42, smoothstep(0.5, rad, length(wp.xz - pool)));
	ALBEDO = a;
	ROUGHNESS = 1.0;
}
