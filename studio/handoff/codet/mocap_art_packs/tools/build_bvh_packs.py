"""Build the BVH-based skill packs (CMU + 100STYLE) in Codet's exact pack schema (MIT, original, Graphy 2).

Run: python3 tools/build_bvh_packs.py
"""
from __future__ import annotations

from pathlib import Path
from mocap_common import (CMU_ATTRIBUTION, CMU_LICENSE, CMU_LICENSE_URL, CMU_RAW_BASE, CMU_TO_METERS, STYLE_ATTRIBUTION,
                          STYLE_LICENSE, STYLE_LICENSE_URL, adapt_100style, clip_to_json, find_raw, load_bvh_any,
                          retarget_bvh_to_20dof, write_manifest, write_pack)

# Codet already ships these 24 CMU clips; never duplicate them here.
# Note: the una-dinosauria mirror ships 77_29 == 139_29 and 77_14 == 139_14 (byte-identical), so those were dropped.
CODET_EXISTING = {"02_01", "02_03", "02_04", "07_01", "09_01", "111_06", "02_05", "13_17", "14_01", "74_03", "76_01", "111_19",
                  "79_96", "80_03", "83_33", "127_13", "127_29", "111_03", "02_06", "13_01", "13_07", "13_10", "13_27", "15_06"}

PACKS = {
    "recovery_getup": {
        "description": "Falls, stumbles, rolls and floor get-ups (face down, side, back) for Jolt balance-recovery training.",
        "goal_tags": ["getup", "recovery", "fall", "stumble", "roll", "balance"],
        "cmu": [("140_01", "Get Up Face Down"), ("140_03", "Get Up Laying on Side"), ("140_08", "Get Up From Ground Laying on Back"),
                ("139_16", "Get Up From Ground"), ("90_16", "fall on face"), ("104_13", "StumbleWalk"),
                ("91_59", "360 smallStumble"), ("111_21", "Roll over")],
        "style": [],
    },
    "parkour_agility": {
        "description": "Run-and-vault, dive rolls, roll-under, running leaps, beam-style balance, one-leg balance, skate push and playground climbing.",
        "goal_tags": ["parkour", "vault", "jump", "roll", "balance", "skate", "climb"],
        "cmu": [("127_25", "Run Jump Over"), ("127_23", "Run Dive Over Roll Run"), ("128_09", "Run Roll Underneath"),
                ("49_04", "run, leap"), ("132_01", "Walk With Arms Out, balancing"), ("49_18", "balance on one leg, outstretched arms"),
                ("134_06", "Skateboard Push Turn Left"), ("01_02", "playground - climb")],
        "style": [],
    },
    "stealth_crouch": {
        "description": "Crouch-walk, toe-crouch, sneaking, sidestep sneak and creeping gaits (CMU) plus long steady crouched gaits (100STYLE).",
        "goal_tags": ["stealth", "crouch", "sneak", "creep", "tiptoe"],
        "cmu": [("136_09", "Walk Crouched"), ("136_13", "Walk on Toes Crouched"), ("139_29", "Sneaking"),
                ("139_14", "Sneak Sideways"), ("139_31", "Sneaking (second take)"), ("120_08", "Mickey sneaky walk")],
        "style": [("Crouched_FW", "crouched forward walk (100STYLE)"), ("OnToesCrouched_FW", "on-toes crouched forward walk (100STYLE)"),
                  ("InTheDark_FW", "feeling-the-way walk in the dark (100STYLE)")],
    },
    "campus_social": {
        "description": "Everyday campus life for Harbor End NPCs and VR: conversation gestures, wave, handshake, sit/stand, stretch-yawn, carrying, phone, sitting on the ground, and styled walks (hands in pockets, on phone, waving, arms folded, rushed).",
        "goal_tags": ["social", "idle", "talk", "wave", "sit", "carry", "phone", "npc"],
        "cmu": [("18_08", "conversation - explain with hand gestures"), ("141_16", "Wave Hello"), ("141_23", "Shake Hands"),
                ("143_18", "Sit Down And Get Up"), ("111_32", "Stretch and yawn"), ("111_36", "Walk and carry"),
                ("79_36", "answering the phone"), ("82_05", "sitting on ground relaxing")],
        "style": [("HandsInPockets_FW", "walk, hands in pockets (100STYLE)"), ("OnPhoneLeft_FW", "walk while on phone (100STYLE)"),
                  ("Waving_FW", "walk while waving (100STYLE)"), ("ArmsFolded_FW", "walk, arms folded (100STYLE)"),
                  ("Rushed_FW", "rushed walk, late for class (100STYLE)")],
    },
}


def main() -> None:
    for name, meta in PACKS.items():
        clips = []
        for cid, desc in meta["cmu"]:
            assert cid not in CODET_EXISTING, cid
            p = find_raw(f"bvh/cmu/{cid}")
            bvh = load_bvh_any(p)
            subj = cid.split("_")[0].zfill(3)
            rc = retarget_bvh_to_20dof(bvh, clip_id=cid, description=desc, source_url=f"{CMU_RAW_BASE}/{subj}/{cid}.bvh",
                                       target_fps=30.0, max_seconds=8.0)
            clips.append(clip_to_json(rc, f"raw/bvh/cmu/{p.name}", {"source_dataset": "CMU", "license": CMU_LICENSE, "attribution": CMU_ATTRIBUTION}))
        for sid, desc in meta["style"]:
            p = find_raw(f"bvh/100style/{sid}")
            bvh = adapt_100style(load_bvh_any(p), start_s=2.0, window_s=8.0)
            rc = retarget_bvh_to_20dof(bvh, clip_id=f"100STYLE_{sid}", description=desc,
                                       source_url="https://www.ianxmason.com/100style/", target_fps=30.0, max_seconds=8.0,
                                       drop_tpose_frame0=True, position_scale=0.01)
            clips.append(clip_to_json(rc, f"raw/bvh/100style/{p.name}", {"source_dataset": "100STYLE", "license": STYLE_LICENSE, "attribution": STYLE_ATTRIBUTION}))
        if meta["style"]:
            lic = f"Mixed per clip: {CMU_LICENSE} + {STYLE_LICENSE}"
            url = f"{CMU_LICENSE_URL} ; {STYLE_LICENSE_URL}"
            att = CMU_ATTRIBUTION + " | " + STYLE_ATTRIBUTION
        else:
            lic, url, att = CMU_LICENSE, CMU_LICENSE_URL, CMU_ATTRIBUTION
        out = write_pack(name, meta["description"], meta["goal_tags"], lic, url, att, clips)
        print(f"{name}: {len(clips)} clips -> {out} ({out.stat().st_size/1e3:.0f} kB)")
    print("manifest:", write_manifest())


if __name__ == "__main__":
    main()
