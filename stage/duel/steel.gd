class_name Steel

const TOUCH := 0.010
const FINE := 0.012
const MOST := 24

static func nearest(a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> Array:
	var u := b - a
	var v := d - c
	var w := a - c
	var uu := u.dot(u)
	var uv := u.dot(v)
	var vv := v.dot(v)
	var uw := u.dot(w)
	var vw := v.dot(w)
	var k := uu * vv - uv * uv
	var s := clampf((uv * vw - vv * uw) / k, 0.0, 1.0) if k > 1e-9 else 0.0
	var t := clampf((uv * s + vw) / vv, 0.0, 1.0) if vv > 1e-9 else 0.0
	s = clampf((uv * t - uw) / uu, 0.0, 1.0) if uu > 1e-9 else 0.0
	var p := a + u * s
	var q := c + v * t
	return [p.distance_to(q), s, t, p, q]

static func steps(x: Dictionary, y: Dictionary, p: Dictionary, q: Dictionary) -> int:
	var far := maxf(maxf(x.tip.distance_to(y.tip), x.cross.distance_to(y.cross)), maxf(p.tip.distance_to(q.tip), p.cross.distance_to(q.cross)))
	return clampi(ceili(far / FINE), 1, MOST)

static func side(a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> float:
	return (b - a).cross(d - c).dot(a - c)

static func blades(a0: Dictionary, a1: Dictionary, b0: Dictionary, b1: Dictionary) -> Dictionary:
	var n := steps(a0, a1, b0, b1)
	var before := 0.0
	var inner := false
	var last := INF
	for i in n + 1:
		var u := i / float(n)
		var a: Vector3 = a0.cross.lerp(a1.cross, u)
		var b: Vector3 = a0.tip.lerp(a1.tip, u)
		var c: Vector3 = b0.cross.lerp(b1.cross, u)
		var d: Vector3 = b0.tip.lerp(b1.tip, u)
		var x := nearest(a, b, c, d)
		var over: bool = x[1] > 0.0 and x[1] < 1.0 and x[2] > 0.0 and x[2] < 1.0
		var hand := side(a, b, c, d)
		if (x[0] < TOUCH and x[0] < last - 0.0002 and i > 0) or (i > 0 and over and inner and hand * before < 0.0 and x[0] < 0.2):
			return {"u": u, "a": x[1] * Man.BLADE, "b": x[2] * Man.BLADE, "at": (x[3] + x[4]) / 2.0}
		before = hand
		last = x[0]
		inner = over
	return {}

static func body(a0: Dictionary, a1: Dictionary, parts: Array) -> Dictionary:
	var n := steps(a0, a1, a1, a1)
	for i in n + 1:
		var u := i / float(n)
		var a: Vector3 = a0.cross.lerp(a1.cross, u)
		var b: Vector3 = a0.tip.lerp(a1.tip, u)
		for part in parts:
			var x := nearest(a, b, part[0], part[1])
			if x[0] < part[2] + 0.006:
				return {"u": u, "along": x[1] * Man.BLADE, "at": x[3], "part": part[3], "deep": part[2] - x[0]}
	return {}
