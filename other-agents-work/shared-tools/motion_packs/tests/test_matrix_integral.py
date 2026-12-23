"""Mathematical invariant tests for MatrixSurfaceIntegral."""
from __future__ import annotations

import numpy as np
import pytest

from motion_packs.matrix_integral import MatrixSurfaceIntegral


def test_zero_weights_equals_exact_rectangle_area():
    m = MatrixSurfaceIntegral(rows=16, cols=20, xlim=(-1.5, 2.5), ylim=(0.5, 3.5))
    expected_area = (2.5 - (-1.5)) * (3.5 - 0.5)  # 4.0 * 3.0 = 12.0
    assert pytest.approx(m.flat_area, abs=1e-12) == expected_area
    assert pytest.approx(m.integrate_surface(), abs=1e-12) == expected_area
    flux = m.integrate_flux()
    assert pytest.approx(flux["excess_area"], abs=1e-12) == 0.0
    assert pytest.approx(flux["curvature_integral"], abs=1e-12) == 0.0


def test_adding_weight_increases_area_and_tilts_normals_inward():
    m = MatrixSurfaceIntegral(rows=21, cols=21, xlim=(0.0, 1.0), ylim=(0.0, 1.0), default_sigma=0.16)
    flat = m.integrate_surface()
    m.fill_spot(10, 10, weight=0.6)
    warped = m.integrate_surface()
    assert warped > flat + 0.05

    # Adding a second weight further changes the surface integral
    m2 = MatrixSurfaceIntegral(rows=21, cols=21, xlim=(0.0, 1.0), ylim=(0.0, 1.0), default_sigma=0.16)
    m2.fill_spot(10, 10, weight=1.2)
    assert m2.integrate_surface() > warped

    # Check neighboring cells around (10, 10) turn their surface normals strictly inward toward the weight
    tilts = m.cell_tilts()
    inward = tilts["inward_alignment"]
    ring_vals = [
        inward[9, 10], inward[11, 10], inward[10, 9], inward[10, 11],
        inward[9, 9], inward[9, 11], inward[11, 9], inward[11, 11],
    ]
    assert all(v > 0.95 for v in ring_vals), f"Expected normals pointing inward, got {ring_vals}"


def test_sub_rectangle_limits_partition_additively():
    m = MatrixSurfaceIntegral(rows=18, cols=24, xlim=(0.0, 2.0), ylim=(0.0, 1.5))
    m.fill_spot(5, 7, weight=0.7)
    m.fill_spot(13, 18, weight=0.45)

    full = m.integrate_surface()
    # Partition into 4 disjoint quadrants
    q1 = m.integrate_surface((0, 9), (0, 12))
    q2 = m.integrate_surface((0, 9), (12, 24))
    q3 = m.integrate_surface((9, 18), (0, 12))
    q4 = m.integrate_surface((9, 18), (12, 24))
    assert pytest.approx(q1 + q2 + q3 + q4, rel=1e-12, abs=1e-12) == full

    # Partition into 3 arbitrary horizontal strips
    s1 = m.integrate_surface((0, 4), None)
    s2 = m.integrate_surface((4, 11), None)
    s3 = m.integrate_surface((11, 18), None)
    assert pytest.approx(s1 + s2 + s3, rel=1e-12, abs=1e-12) == full
