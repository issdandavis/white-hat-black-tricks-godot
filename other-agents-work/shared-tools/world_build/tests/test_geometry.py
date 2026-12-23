import math

from world_build import geometry as G


def test_footprint_rotation_matches_godot():
    pts = G.footprint_polygon(0, 0, 2, 1, 90)
    xs = sorted(round(p[0], 6) for p in pts)
    zs = sorted(round(p[1], 6) for p in pts)
    assert xs[0] == -0.5 and xs[-1] == 0.5 and zs[0] == -1 and zs[-1] == 1


def test_overlap_touching_and_separate():
    a = G.rect_polygon(0, 0, 1, 1)
    assert G.polygons_overlap(a, G.rect_polygon(0.5, 0.5, 2, 2))
    assert not G.polygons_overlap(a, G.rect_polygon(1, 0, 2, 1))  # touching edge
    assert not G.polygons_overlap(a, G.rect_polygon(3, 3, 4, 4))
    assert G.polygons_overlap(G.footprint_polygon(0, 0, 2, 2, 45), G.rect_polygon(0.9, -0.1, 1.5, 0.1))


def test_distances():
    a = G.rect_polygon(0, 0, 1, 1)
    assert math.isclose(G.polygon_distance(a, G.rect_polygon(3, 0, 4, 1)), 2.0)
    assert G.polygon_distance(a, G.rect_polygon(0.5, 0.5, 2, 2)) == 0
    assert math.isclose(G.polyline_polygon_distance([(-5, 3), (5, 3)], a), 2.0)
    assert G.point_in_polygon((0.5, 0.5), a) and not G.point_in_polygon((2, 2), a)
    assert math.isclose(G.polyline_length([(0, 0), (3, 4), (3, 5)]), 6.0)
