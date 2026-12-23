"""Motion-Capture Skill Packs, Custom Matrix-Surface Integral, and Dispersion Library (MIT, original)."""
from .body_dofs import DOF_NAMES, DOF_LIMITS, DOF_AXES, NUM_DOFS, clamp_q
from .bvh_parser import BVHData, parse_bvh
from .retarget import retarget_bvh_to_20dof
from .pack_loader import SkillPack, SkillBank, load_pack, load_all_packs, jack_in, verify_pack
from .matrix_integral import MatrixSurfaceIntegral
from .dispersion import Dispersion

__all__ = [
    "DOF_NAMES",
    "DOF_LIMITS",
    "DOF_AXES",
    "NUM_DOFS",
    "clamp_q",
    "BVHData",
    "parse_bvh",
    "retarget_bvh_to_20dof",
    "SkillPack",
    "SkillBank",
    "load_pack",
    "load_all_packs",
    "jack_in",
    "verify_pack",
    "MatrixSurfaceIntegral",
    "Dispersion",
]
