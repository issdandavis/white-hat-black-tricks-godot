# Posters, signs and boards, first set (Graphy 2)

All thirteen pictures (plus the contact sheet) are original, drawn in code (`../src/posters_*.py`, Python + Pillow). No outside images and no photos. Fonts are logged in `../LICENSES.md`.
Every file is a PNG with alpha at a game-ready size. Use `CONTACT_SHEET.png` for a quick look at all of them.
Gamer Grok: the "Where it goes" column matches the Cafe Row plan in `../ART_PUNCH_LIST.md` (fixes 9, 10, 11). These are textures only. Each one maps onto a flat quad, so no new models are needed.

| File | Size | Where it goes | Notes |
|---|---|---|---|
| `mural_zeus_chief_lightning_officer_2048x1024.png` | 2048×1024 (2:1) | Laundromat **side wall**, about 6 × 3 m, centred about 2 m up. A separate portrait for Jules's room is `poster_zeus_chief_lightning_officer_1024x1408.png` | "ZEUS: Chief Lightning Officer", ironing with a lightning bolt. "The gods gave us fire, thunder, and laundry day. Only one of those was a gift." |
| `poster_zeus_chief_lightning_officer_1024x1408.png` | 1024×1408 (portrait) | **Jules's room**, punch list #15 | Same Zeus as the mural, clipboard and lightning, "CHIEF LIGHTNING OFFICER / Whites stay white. Colors stay cold. Nobody asks how." Employee of the eon. |
| `ad_hermes_express_2048x512.png` | 2048×512 (4:1) | **Bus-stop shelter** ad panel (about 2.4 × 0.6 m) or the side of a delivery van | "HERMES EXPRESS: Be like water. Arrive like water. Eventually." Small print: "Your parcel took the river, a raft, and one wrong turn at Venice. · Tracking: it's a journey" |
| `ad_harbor_transit_2048x512.png` | 2048×512 (4:1) | The **bus** side panel and the second bus-stop panel | "HARBOR TRANSIT: Ride the bus or walk the hill." Small print: "Even an NBA player can't hit every shot. Next bus: soon-ish." |
| `poster_atlas_fitness_1024x1408.png` | 1024×1408 (≈ 3:4) | Gym wall / the basement gym poster. Poster size about 0.6 × 0.8 m | "ATLAS FITNESS: Put in enough X, you get enough Y." Small print: "Atlas holds up the sky so the gods can nap · re-rack your planets" |
| `poster_joust_night_1024x1408.png` | 1024×1408 | **Student Union** notice board, the cafe window, the bus shelter side | "JOUST NIGHT · Friday · 8 pm · Student Union lawn. BRING A HORSE OR BE THE HORSE." Small print: "Bucket accepted as helmet · nobles pay full price, peasants get pretzels" |
| `board_cafe_quest_board_1024x1024.png` | 1024×1024 | Cafe wall noticeboard, about 1 × 1 m, at 1.4 m high | Seven notes: WANTED (brave hero to fix the milk frother, reward 1 free scone); LOST (one raft, last seen going downriver, "the river won"); WRITERS' GUILD ("Woods hold up a sentence. We hold up the woods."); DRAGON SIGHTING (it's the espresso machine); KNIGHTS WANTED (trivia night for "knights, squires, serfs, everybody", "nobles pay for the pretzels"); "Either study a major or live as a minor. Tuition due Friday."; Open mic: bard needed ("Homer's been talking smack again") |
| `board_cafe_chalkboard_1024x1024.png` | 1024×1024 | Cafe sidewalk A-frame chalkboard, about 0.6 × 0.9 m (crop the bottom if you want it portrait) | TODAY: Ambrosia Latte ("the gods kept it to themselves. we didn't."), Black Hole Cold Brew ("drink it or orbit it"), The Knight Shift ("for whoever's working the late one"), Scone of Destiny ("1 free per hero!!"). Footer: "Put in enough coffee, you get enough essay." |
| `sign_rocket_ride_1024x1024.png` | 1024×1024 | Kiddie-ride sign outside **Pixel Arcade**, on a pole at about 1.6 m | "ROCKET RIDE 50¢". Small print: "Space, the moon, or the end of the block. Mostly the block. · riders under 40 lbs" |
| `quiet_name_log_page_1024x1408.png` | 1024×1408 | **Inspect view** or notebook prop of the Name Log (a page in Jules's notebook or on his desk). Not on the street | See ART_DIRECTION §0A. Copy unchanged (quiet tone kept) |
| `quiet_printed_write_up_1024x1408.png` | 1024×1408 | Printed-page prop for the story beat (on a desk or in a hand), or the inspect view | A redacted name with a handwritten correction. Margin note, in Issac's either/or style: "it wasn't him. check the logs. someone used his login. they could ask him or blame him. blaming was cheaper." The night IT tech is Nate Briggs (Peyton, Dec 4). System: HarborNet housing records. Action: written up, overnight shifts suspended. |
| `quiet_carved_bird_on_shelf_1024x1024.png` | 1024×1024 | Painted card behind the shelf for a lit still-life, or as an **inspect-view image**. A 3D carved bird model is still to do | Keep the same bird in the same place from scene to scene |
| `CONTACT_SHEET.png` | 2800×3100 | Not for the game. Just for review | |

## Copy pass (Fri Dec 4, about 4:15 PM PT)
All the joke copy was rewritten in Issac's own voice (see ART_DIRECTION §15, the voice guide). Five lines are his, already approved: the major/minor line, the gods' gifts, "Be like water", the woods line, and "Put in enough X, you get enough Y." The three quiet pieces keep their tone. Names and wording on the Name Log and the write-up were redrawn on Dec 4 from Peyton's check in `docs/research/graphy2_mara_look_and_names.md`.

## Rules for placing them
1. **The quiet pieces go in quiet places** (desk, shelf, notebook), and never beside a joke poster. A joke can come before a dark beat but never on top of it (ART_DIRECTION §0A).
2. Set them as unshaded, or with a light emission of about 0.15, so the text stays readable at dusk. Use mipmaps and anisotropic filtering at 4× or better.
3. Use `texture_filter = linear_mipmap_anisotropic`. Nothing here is pixel art.
4. The pictures keep their paper and grain baked in, so don't add another normal map.

## About names and asterisks
In-game made-up people carry an asterisk (like "Dot*"). Brand and joke names here ("Hermes Express", "Harbor Transit", "Atlas Fitness") are not asterisked, to keep the signs clean. The three quiet pieces have **no asterisks on purpose**. Peyton confirmed the names and wording on Dec 4 (`docs/research/graphy2_mara_look_and_names.md`): Mrs. Okafor, Riley Cho (2nd-floor hall), Lena Brandt, Tomás Reyes (late-bus rider), Walt, Imani Brooks, J. Park, and Nate Briggs (the night IT tech; "it wasn't him," RECORD 4471). The carved-bird picture has no names. Source: `../src/posters_quiet.py`.

## To rebuild
```
cd ../src
python3 posters_gods.py && python3 posters_knights_scifi.py && python3 posters_quiet.py && python3 posters_contact_sheet.py
```
