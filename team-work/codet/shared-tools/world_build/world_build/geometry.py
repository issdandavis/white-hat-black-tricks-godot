"""2D top-down geometry on the X/Z plane (metres). +x east, +z south, rot_y in degrees (Godot rotation.y)."""
import math

EPS = 1e-6


def footprint_polygon(x, z, w, d, rot_y_deg=0.0, scale=1.0):
    """Corners of an entity footprint (w along local X, d along local Z) rotated like Godot's rotation.y."""
    a = math.radians(rot_y_deg)
    c, s = math.cos(a), math.sin(a)
    hw, hd = w * scale / 2.0, d * scale / 2.0
    pts = []
    for lx, lz in ((-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)):
        # Godot basis for rotation about +Y: x' = c*x + s*z ; z' = -s*x + c*z
        pts.append((x + c * lx + s * lz, z - s * lx + c * lz))
    return pts


def bbox(points):
    xs = [p[0] for p in points]
    zs = [p[1] for p in points]
    return (min(xs), min(zs), max(xs), max(zs))


def rect_polygon(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def _axes(poly):
    out = []
    n = len(poly)
    for i in range(n):
        x1, z1 = poly[i]
        x2, z2 = poly[(i + 1) % n]
        ex, ez = x2 - x1, z2 - z1
        ln = math.hypot(ex, ez)
        if ln > EPS:
            out.append((-ez / ln, ex / ln))
    return out


def _project(poly, ax):
    vals = [p[0] * ax[0] + p[1] * ax[1] for p in poly]
    return min(vals), max(vals)


def polygons_overlap(a, b, tol=1e-4):
    """True if two convex polygons overlap by more than `tol` (touching edges do not count)."""
    for ax in _axes(a) + _axes(b):
        amin, amax = _project(a, ax)
        bmin, bmax = _project(b, ax)
        if amax - bmin <= tol or bmax - amin <= tol:
            return False
    return True


def point_segment_distance(p, a, b):
    ax, az = a
    bx, bz = b
    px, pz = p
    dx, dz = bx - ax, bz - az
    L2 = dx * dx + dz * dz
    if L2 < EPS * EPS:
        return math.hypot(px - ax, pz - az)
    t = max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / L2))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


def _segments_intersect(p1, p2, p3, p4):
    def orient(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    d1, d2 = orient(p3, p4, p1), orient(p3, p4, p2)
    d3, d4 = orient(p1, p2, p3), orient(p1, p2, p4)
    return ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0))


def segment_segment_distance(a1, a2, b1, b2):
    if _segments_intersect(a1, a2, b1, b2):
        return 0.0
    return min(point_segment_distance(a1, b1, b2), point_segment_distance(a2, b1, b2),
               point_segment_distance(b1, a1, a2), point_segment_distance(b2, a1, a2))


def point_in_polygon(p, poly):
    """Convex or simple polygon; boundary counts as inside."""
    x, z = p
    inside = False
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if point_segment_distance(p, a, b) <= EPS:
            return True
        if (a[1] > z) != (b[1] > z):
            xi = a[0] + (z - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
            if x < xi:
                inside = not inside
    return inside


def polygon_distance(a, b):
    """0 if overlapping/touching, else min edge-to-edge distance."""
    if polygons_overlap(a, b, tol=0.0) or point_in_polygon(a[0], b) or point_in_polygon(b[0], a):
        return 0.0
    best = math.inf
    for i in range(len(a)):
        for j in range(len(b)):
            best = min(best, segment_segment_distance(a[i], a[(i + 1) % len(a)], b[j], b[(j + 1) % len(b)]))
    return best


def polyline_polygon_distance(points, poly):
    best = math.inf
    for i in range(len(points) - 1):
        for j in range(len(poly)):
            best = min(best, segment_segment_distance(points[i], points[i + 1], poly[j], poly[(j + 1) % len(poly)]))
        if point_in_polygon(points[i], poly):
            return 0.0
    if points and point_in_polygon(points[-1], poly):
        return 0.0
    return best


def polyline_length(points):
    return sum(math.hypot(points[i + 1][0] - points[i][0], points[i + 1][1] - points[i][1])
               for i in range(len(points) - 1))
