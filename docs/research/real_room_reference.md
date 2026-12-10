# Real room reference (from Issac's photos, Dec 4, 2026)

These notes come from six photos Issac took of his own bedroom, for clutter and spatial reference. They describe his real room. Use them for scale, layout and lived-in detail in Jules's basement room and in Buy Bot's Dorm Room Simulator. The photos themselves are not copied into the project.

## Layout (walking in from the hall door)
- **Room:** a small bedroom with warm beige walls, beige carpet, dark wood door and window trim, a white six-panel door and a ceiling light fixture.
- **Door wall:** the hall door has a light switch beside it. A dial thermostat and a small wall-mounted fan heater sit near the floor. Towels hang over the doors.
- **Window wall:** a wide window with white horizontal blinds. Under it, a black metal-frame bed (curved head rail with finials) is pushed against the wall.
- **Bed corner:** two black hard guitar cases lean upright between the bed and the side wall.
- **Desk corner:** past the bed, a brass floor lamp with a bell shade and a round glass side table built in, then a folding table used as the desk, then a dark wood dresser along the next wall.
- **Mirror dresser:** a second dark wood dresser with a big framed mirror, facing the bed.
- **Closet:** white bifold doors with a wire shelf and a hanging rod.

## Clutter and props by zone
**Bed:** a red and black buffalo-check blanket, plaid and blue pillows, a gray striped duvet bunched up, piles of dark clothes and jackets, a cream towel, and a spiral notebook lying open on top.

**Lamp table:** a phone on its charger, a tablet or e-reader, and a charging cable trailing to the floor. A brown paper shopping bag sits on the floor beside it.

**Desk (folding table with a brown paisley cloth):** an open laptop with a green-lit keyboard (the HP Pavilion), a tablet on a stand, a wood-framed picture leaning on the wall, a mouse, tangled cables, a small screwdriver set, red over-ear headphones, a black bag and some small boxes. A blue folding camp chair serves as the desk chair.

**Low dresser:** a white mug, a clear plastic drawer organizer with a green book on top, loose papers, a small glass jar and little boxes.

**Mirror dresser:** water bottles (one orange-capped sports drink), a drinking glass, a small red box, and a stack of black work caps with red logos. A black-and-white patterned shirt is draped over the side.

**Closet:** about 30 white plastic hangers holding T-shirts in black, gray, blue and teal, plus jackets. Caps and folded clothes sit on the wire shelf next to a clear storage bin. On the floor: a black Fender guitar amp, a clear blue-lid bin, shoes, a dark backpack, and a stray hanger on the carpet.

**Floor:** a sock by the door, a big black backpack near the dresser, and the camp chair loaded with jackets in the corner.

## Lighting
- **Day:** soft light through the blinds from one window. The walls stay warm and fairly dim.
- **Evening:** warm yellow from the floor lamp and the ceiling fixture, with a cool blue glow from the laptop and tablet screens. It's cozy, not gloomy, which matches the "lived-in, not trashed" goal in next_gen_look_reference.md.

## Ideas for the game
- **Clutter:** it's mostly clothes, cables and bottles, not trash. Cleanup can mean folding laundry, hanging shirts, tidying cables and clearing bottles, each a small satisfying task.
- **Rig corner:** the desk corner is the natural spot for dorm_purchase_props_spec.md. The Pavilion goes on the folding table, the GPU build outline goes on the floor beside it, and an upgrade to a real chair can come later as a reward.
- **Hobby props:** the guitar cases and Fender amp work as a music side activity or a mood booster.
- **Work caps:** these hint at a part-time job, which fits the anime and manhwa college tropes in real_vs_vr_world_reference.md. Use an original restaurant logo in game, not the real brand.
- **Scale:** a full or queen bed, two dressers and a folding desk fill the room, so it should feel tight and personal.

## Photos (added Dec 4, 2:24 PM PT)
Issac OK'd using his room photos to design the 3D room. They're at `/workspace/room-reference-photos/` (01_desk_corner, 02_bed_from_foot, 03_mirror_dresser_view, 04_closet, 05_door_wall, 06_bed_and_guitar_cases). Keep them outside the game folder and exports, and use them as modeling reference only. Photo 03 is a mirror selfie, so use it for the dresser, the caps and the room depth, not as a character model.

## VR / hands-on goal
Issac's direction: it should feel like wearing an Oculus/Quest headset, walking into the room in 3D, and touching and picking things up.
- **Grab everything small:** mug, bottles, caps, notebook, phone, tablet, screwdriver set, headphones, hangers, clothes and the purchased parts. Each gets a physics body and a grab point.
- **Pick-up feel:** objects follow the hand with a little weight lag. Heavier items (Fender amp, guitar case, backpack) need two hands or drag instead.
- **Use, not just hold:** put on a cap, hang a shirt (it snaps to the rod), fold laundry into a drawer, plug in a cable, open the dresser drawers and bifold closet doors, and flip the light switch and thermostat.
- **Install parts by hand:** pick up the RAM stick, line it up over the Pavilion slot, push to click, and see the in-game PC get faster. The planned GPU parts stay as outlines until owned.
- **Both input modes:** the same actions work with mouse and keyboard or a gamepad (look, press to grab), so VR is optional. Godot 4.7 has built-in OpenXR support for a later Quest build.
- **Feedback:** a soft highlight on things in reach, a small sound on grab or set-down, and a controller rumble in VR.
