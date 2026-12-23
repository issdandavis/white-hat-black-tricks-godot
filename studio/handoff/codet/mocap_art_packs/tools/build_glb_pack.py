"""Build universal_game_anims.json from the CC0 Quaternius Universal Animation Library 1 + 2 (Standard) GLBs (MIT, original, Graphy 2)."""
from __future__ import annotations

from glb_anim_to_20dof import convert_glb
from mocap_common import QUAT_ATTRIBUTION, QUAT_LICENSE, QUAT_LICENSE_URL, RAW_DIR, write_manifest, write_pack

SRC = {
    "UAL1": ("quaternius_ual/UAL1_Standard.glb", "https://quaternius.com/packs/universalanimationlibrary.html"),
    "UAL2": ("quaternius_ual/UAL2_Standard.glb", "https://quaternius.com/packs/universalanimationlibrary2.html"),
}


def main() -> None:
    clips = []
    for prefix, (rel, url) in SRC.items():
        clips += convert_glb(RAW_DIR / rel, prefix=prefix, source_url=url,
                             extra={"source_dataset": f"Quaternius {prefix} Standard", "license": QUAT_LICENSE, "attribution": QUAT_ATTRIBUTION})
    out = write_pack(
        "universal_game_anims",
        "Hand-keyed CC0 game animations (Quaternius Universal Animation Library 1+2 Standard): locomotion, crouch, jump, roll, slide, climb-up, "
        "sit/talk/phone/fold-arms idles, carry, interact, pistol, punch/hook, sword/shield combos, hit/knockback/death, lay-to-idle get-up, farming, zombie.",
        ["game", "locomotion", "combat", "social", "interact", "parkour", "npc"],
        QUAT_LICENSE, QUAT_LICENSE_URL, QUAT_ATTRIBUTION, clips)
    print(f"universal_game_anims: {len(clips)} clips -> {out} ({out.stat().st_size/1e3:.0f} kB)")
    print("manifest:", write_manifest())


if __name__ == "__main__":
    main()
