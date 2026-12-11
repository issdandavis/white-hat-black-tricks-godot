"""Design tokens for the control-facing UI (Graphy 2, Dec 9 2026). One place for every hex, size and font path.
Palette comes from art-work/ART_DIRECTION.md section 2, the day-summary mockup (core_loop_visuals) and the Lampwell Dive notes."""
import json, os
ART = "/workspace/college-hacker-game/art-work"
OUT = f"{ART}/ui/controls"
FONTDIR = "/usr/share/fonts/truetype/sand-box/google"
FONTS = {  # all SIL OFL 1.1
    "fredoka": f"{FONTDIR}/Fredoka/Fredoka-VariableFont_wdth,wght.ttf",
    "inter": f"{FONTDIR}/Inter/Inter-VariableFont_opsz,wght.ttf",
    "plex_serif": f"{FONTDIR}/IBM Plex Serif/IBMPlexSerif-Medium.ttf",
    "plex_serif_italic": f"{FONTDIR}/IBM Plex Serif/IBMPlexSerif-Italic.ttf",
    "plex_mono": f"{FONTDIR}/IBM Plex Mono/IBMPlexMono-Medium.ttf",
}
C = dict(
    ink="#1C1B1A", paper="#F4EFE6", paper_hi="#FBF8F2", lip="#BDB3A0", hairline="#E0D8CC", mute="#6A6560", mute_dk="#A39C90",
    night="#1A1916", plate="#2B2A33", plate_hi="#3A3944", plate_line="#4A4752",
    gold="#FFCC40", gold_deep="#C9A227", coral="#FF3D6B", amber="#FFA45A", warm_white="#EFEDE8",
    teal="#4A6B62", steel="#5A6E80", copper="#C4844A", sky="#7FA8C9", linen="#3F8F86",
    celadon="#3EE0C4", electrum="#E8D6A0", dive_plate="#0B2E36", dive_fog="#1A3C40",
    pad_a="#3E9E78", pad_b="#D5603F", pad_x="#3F7FCB", pad_y="#E0A21F", pad_pink="#C45A9A",
)
# action-type looks for world-space prompts: accent colour, icon name, verb pattern
PROMPT_TYPES = {
    "talk":   dict(accent="#FFCC40", icon="bubble",  verb="Talk",     plate=C["plate"]),
    "use":    dict(accent="#5CC4B4", icon="cog",     verb="Use",      plate=C["plate"]),
    "pickup": dict(accent="#C4844A", icon="grab",    verb="Pick up",  plate=C["plate"]),
    "sit":    dict(accent="#7FA8C9", icon="chair",   verb="Sit",      plate=C["plate"]),
    "door":   dict(accent="#FFA45A", icon="door",    verb="Go in",    plate=C["plate"]),
    "dive":   dict(accent="#3EE0C4", icon="diamond", verb="Dive",     plate=C["dive_plate"]),
}
def dump():
    json.dump({"colors": C, "prompt_types": PROMPT_TYPES, "fonts": {k: os.path.basename(v) for k, v in FONTS.items()}}, open(f"{OUT}/ui_tokens.json", "w"), indent=1)
