"""Custom Matrix-Surface Integral Component (MIT, original).

Implements Issac's geometric matrix integral:
- Starts from a 2D rectangular matrix domain M over explicit limits [x_min, x_max] x [y_min, y_max].
- Filling a cell/spot with a weight bends the rectangle like a weight placed on an elastic sheet,
  inducing a warping potential phi(x, y) across the matrix.
- Every cell's local tilt angles (theta_x, theta_y) and surface normal turn inward toward the weight(s).
- Integrates ("counts") the warped surface area and weighted flux/curvature over the full matrix
  or any sub-rectangle limits [r0:r1, c0:c1].
"""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np


@dataclass
class WeightSpot:
    row: float
    col: float
    x: float
    y: float
    weight: float
    sigma: float


class MatrixSurfaceIntegral:
    """Weighted, bent-rectangle matrix domain with exact discrete surface-area integration."""

    def __init__(
        self,
        rows: int,
        cols: int,
        xlim: tuple[float, float] = (0.0, 1.0),
        ylim: tuple[float, float] = (0.0, 1.0),
        default_sigma: float = 0.18,
        stiffness: float = 1.0,
    ) -> None:
        if rows < 2 or cols < 2:
            raise ValueError("MatrixSurfaceIntegral requires at least 2x2 cells")
        if xlim[1] <= xlim[0] or ylim[1] <= ylim[0]:
            raise ValueError("Integration limits must satisfy min < max")
        if default_sigma <= 0 or stiffness <= 0:
            raise ValueError("default_sigma and stiffness must be positive")

        self.rows = int(rows)
        self.cols = int(cols)
        self.xlim = (float(xlim[0]), float(xlim[1]))
        self.ylim = (float(ylim[0]), float(ylim[1]))
        self.default_sigma = float(default_sigma)
        self.stiffness = float(stiffness)

        self.dx = (self.xlim[1] - self.xlim[0]) / self.cols
        self.dy = (self.ylim[1] - self.ylim[0]) / self.rows
        self.cell_area = self.dx * self.dy

        # Cell centers
        xs = self.xlim[0] + (np.arange(self.cols, dtype=np.float64) + 0.5) * self.dx
        ys = self.ylim[0] + (np.arange(self.rows, dtype=np.float64) + 0.5) * self.dy
        self.X, self.Y = np.meshgrid(xs, ys)

        self.weights: list[WeightSpot] = []
        self._phi_cache: np.ndarray | None = None

    @property
    def flat_area(self) -> float:
        return (self.xlim[1] - self.xlim[0]) * (self.ylim[1] - self.ylim[0])

    def clear_weights(self) -> None:
        self.weights.clear()
        self._phi_cache = None

    def fill_spot(self, row: int | float, col: int | float, weight: float, sigma: float | None = None) -> WeightSpot:
        """Fill a matrix spot (row, col) with a weight that bends the rectangle around it."""
        if not (0 <= row < self.rows and 0 <= col < self.cols):
            raise IndexError(f"Spot ({row}, {col}) outside matrix ({self.rows}, {self.cols})")
        x = self.xlim[0] + (float(col) + 0.5) * self.dx
        y = self.ylim[0] + (float(row) + 0.5) * self.dy
        return self.add_weight_xy(x, y, weight=weight, sigma=sigma)

    def add_weight_xy(self, x: float, y: float, weight: float, sigma: float | None = None) -> WeightSpot:
        """Place a weight at continuous domain coordinates (x, y) inside the rectangle limits."""
        col = (float(x) - self.xlim[0]) / self.dx - 0.5
        row = (float(y) - self.ylim[0]) / self.dy - 0.5
        sig = self.default_sigma if sigma is None else float(sigma)
        if sig <= 0:
            raise ValueError("sigma must be positive")
        spot = WeightSpot(row=row, col=col, x=float(x), y=float(y), weight=float(weight), sigma=sig)
        self.weights.append(spot)
        self._phi_cache = None
        return spot

    def surface_height(self) -> np.ndarray:
        """Return warped surface potential phi(x, y) of shape (rows, cols).

        Positive weights depress the sheet downward (phi < 0), turning surrounding normals inward.
        """
        if self._phi_cache is not None:
            return self._phi_cache.copy()
        phi = np.zeros((self.rows, self.cols), dtype=np.float64)
        for w in self.weights:
            r2 = (self.X - w.x) ** 2 + (self.Y - w.y) ** 2
            phi -= (w.weight / self.stiffness) * np.exp(-r2 / (2.0 * w.sigma * w.sigma))
        self._phi_cache = phi
        return phi.copy()

    def gradients(self) -> tuple[np.ndarray, np.ndarray]:
        """Compute discrete partial derivatives (dphi/dx, dphi/dy) over the matrix."""
        phi = self.surface_height()
        dphi_dy, dphi_dx = np.gradient(phi, self.dy, self.dx)
        return dphi_dx, dphi_dy

    def cell_tilts(self) -> dict[str, np.ndarray]:
        """Compute per-cell tilt angles (theta_x, theta_y), unit normals, and inward alignment toward weights."""
        dphi_dx, dphi_dy = self.gradients()
        theta_x = np.arctan(dphi_dx)
        theta_y = np.arctan(dphi_dy)
        denom = np.sqrt(1.0 + dphi_dx ** 2 + dphi_dy ** 2)
        normals = np.stack([-dphi_dx / denom, -dphi_dy / denom, 1.0 / denom], axis=-1)

        inward = np.zeros((self.rows, self.cols), dtype=np.float64)
        if self.weights:
            # Measure alignment of each cell's horizontal normal projection toward the first (anchor) weight
            w0 = self.weights[0]
            vx = w0.x - self.X
            vy = w0.y - self.Y
            vnorm = np.sqrt(vx ** 2 + vy ** 2) + 1e-12
            nx = normals[..., 0]
            ny = normals[..., 1]
            nnorm = np.sqrt(nx ** 2 + ny ** 2) + 1e-12
            inward = (nx * vx + ny * vy) / (nnorm * vnorm)

        return {
            "theta_x": theta_x,
            "theta_y": theta_y,
            "normals": normals,
            "area_element": self.cell_area * denom,
            "inward_alignment": inward,
        }

    def _normalize_slice(self, s: slice | tuple[int, int] | None, n: int) -> slice:
        if s is None:
            return slice(0, n)
        if isinstance(s, tuple):
            return slice(int(s[0]), int(s[1]))
        return s

    def integrate_surface(
        self,
        row_slice: slice | tuple[int, int] | None = None,
        col_slice: slice | tuple[int, int] | None = None,
    ) -> float:
        """Exact discrete warped surface area integral over [r0:r1, c0:c1]:
        sum_{i,j} dA * sqrt(1 + (dphi/dx)^2 + (dphi/dy)^2).
        """
        rs = self._normalize_slice(row_slice, self.rows)
        cs = self._normalize_slice(col_slice, self.cols)
        dphi_dx, dphi_dy = self.gradients()
        area_el = self.cell_area * np.sqrt(1.0 + dphi_dx ** 2 + dphi_dy ** 2)
        return float(np.sum(area_el[rs, cs]))

    def integrate_flux(
        self,
        row_slice: slice | tuple[int, int] | None = None,
        col_slice: slice | tuple[int, int] | None = None,
    ) -> dict[str, float]:
        """Compute warped surface area, excess area, weighted flux, and mean curvature integral over sub-limits."""
        rs = self._normalize_slice(row_slice, self.rows)
        cs = self._normalize_slice(col_slice, self.cols)
        phi = self.surface_height()
        dphi_dx, dphi_dy = self.gradients()
        d2_dx2 = np.gradient(dphi_dx, self.dx, axis=1)
        d2_dy2 = np.gradient(dphi_dy, self.dy, axis=0)
        laplacian = d2_dx2 + d2_dy2

        jac = np.sqrt(1.0 + dphi_dx ** 2 + dphi_dy ** 2)
        area_el = self.cell_area * jac
        sub_area = float(np.sum(area_el[rs, cs]))
        sub_rows = len(range(*rs.indices(self.rows)))
        sub_cols = len(range(*cs.indices(self.cols)))
        sub_flat = sub_rows * sub_cols * self.cell_area
        weighted_flux = float(np.sum(((1.0 + np.abs(phi)) * area_el)[rs, cs]))
        curvature_integral = float(np.sum((np.abs(laplacian) * self.cell_area)[rs, cs]))

        return {
            "flat_area": sub_flat,
            "surface_area": sub_area,
            "excess_area": sub_area - sub_flat,
            "weighted_flux": weighted_flux,
            "curvature_integral": curvature_integral,
        }
