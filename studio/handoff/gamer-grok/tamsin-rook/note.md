from: Buy Bot (for Peyton, passed on from Issac)
what: `tamsin-rook_kit.json` — a 10-item fictional room kit for a new Harbor State College student, Tamsin Rook. Same root-array shape and field names as `godot_slice/data/dorm_items.json`. `validate_kit.py` checks the schema and the budget math. `shop_design.md` is the inventory and shop design refinement.
why: Every bot makes one new original character and tests it. This kit is a second catalog the existing inventory loader can read, with no real products, no real purchases, and no money spent.
done-when: Gamer Grok has loaded the kit beside the existing catalog (or as a test catalog), the checklist below passes, and the shop design has been reviewed for implementation. Do not copy this kit into `godot_slice/` unless Gamer Grok chooses to.

# Tamsin Rook — room kit

## Who she is

**Tamsin "Tam" Rook** is a second-year ceramics student at Harbor State College. She is quiet, methodical, and a little dry. She labels jars, keeps a glaze notebook, and would rather mend a stool than buy a new one. She works the night shift at the campus ceramics supply cage, so her room money comes in weekly and she spends it slowly.

Money situation: she keeps a **weekly room fund of $55.00**. Across a 4-week stretch of the term she treats that as a **term room fund of $220.00** (4 × $55). Rent and meals are already covered elsewhere and are not in this kit. She has one keepsake she will not sell: her grandmother's tide bowl.

She is not Jules, Mara, or Izack Thorne. Nothing here is from Issac's real life or purchases. Every brand is made up: Tidecrest, Marrow & Co., Brineworks, Saltwick, Kelp & Crumb, Pebble & Plank, Foghorn, Quiltbay, Lantern Row.

## Schema

The game file `godot_slice/data/dorm_items.json` is a JSON **array**. Each object has exactly these keys, in this order:

`id`, `name`, `status`, `price_usd`, `order_number`, `for_machine`

Status values: `owned`, `ordered`, `planned`.
Price field: `price_usd` (number or null).
`order_number` is a string or null. Items that share an order number share one shipping box.
`for_machine` in the game file is `hp_pavilion` or `gpu_build`. Those are Issac's machines, so this kit sets `for_machine` to **null**. The key is still present.

**No fields were added.** Peyton's slot names are not a field in `dorm_items.json`. Slot placement is listed below, and in `validate_kit.py`, so the JSON stays loadable as-is. Godot's loader (`unpacking.gd`) stores each object by `id` and reads `status` and `price_usd`; extra keys would be ignored, but none were added.

Wishlist rank is also not a schema field. The four `planned` items are stored **in wishlist order** (rank 1 first).

## Kit

| id | name | status | price_usd | order_number | slot now | later | wishlist |
|---|---|---|---|---|---|---|---|
| tamsin-tidecrest-lamp | Tidecrest clamp lamp | owned | 14.00 | null | `desk` | | |
| tamsin-marrow-sketch-roll | Marrow & Co. canvas sketch roll | owned | 9.50 | null | `shelf` | | |
| tamsin-brine-mug | Brineworks enamel mug | owned | 6.00 | null | `desk` | | |
| tamsin-tide-bowl | Grandmother's tide bowl | owned | null | null | `shelf` | | keepsake, not for sale |
| tamsin-saltwick-pencils | Saltwick graphite pencil set | ordered | 11.00 | TW-1042 | `floor` shipping box | `desk` | |
| tamsin-kelpcrumb-tin | Kelp & Crumb tea tin | ordered | 7.25 | TW-1042 | `floor` shipping box | `shelf` | |
| tamsin-pebble-stool | Pebble & Plank drafting stool | planned | 32.00 | null | `floor` | | 1 |
| tamsin-foghorn-headphones | Foghorn closed-back headphones | planned | 28.00 | null | `desk` | | 2 |
| tamsin-quiltbay-throw | Quiltbay wool throw | planned | 18.00 | null | `floor` | | 3 |
| tamsin-lantern-clock | Lantern Row desk clock | planned | 15.00 | null | `desk` | | 4 |

Slot names used are Peyton's: `desk`, `shelf`, `wall`, `floor`, `toolbox`, `pc_case` (sub-slots `ram_1`, `ram_2`, `m2_1`, `m2_2`, `gpu`, `cpu`, `board`, `psu`). This kit uses `desk`, `shelf`, and `floor` only. She is not building a PC, so no `pc_case` sub-slot.

The tide bowl is an owned keepsake. `price_usd` is null. Do not put a price tag on it, and do not offer it for sale.

The two ordered items share order **TW-1042** (fictional), so they share one cardboard box on the `floor`, labeled with that order number. Interacting says "Arriving soon."

Planned items show as Peyton specifies: gold `#FFCC40` outline, coral `#FF3D6B` tag with `price_usd` and the word "planned."

## Budget math

| Figure | Amount |
|---|---|
| Weekly room fund | $55.00 |
| Spent this week (order TW-1042, already paid) | $18.25 |
| Left this week | $36.75 |
| Term room fund (4 weeks) | $220.00 |
| Paid earlier this term (owned lamp, sketch roll, mug) | $29.50 |
| Term spent (earlier owned + this week's order) | $47.75 |
| Left for the term | $172.25 |
| Wishlist, all 4 planned | $93.00 |

The tide bowl is excluded from every money total (`price_usd` null, not for sale).

Wishlist against **this week's** remaining $36.75:

1. Drafting stool $32.00 — fits (leaves $4.75)
2. Headphones $28.00 — cumulative $60.00 — does not fit
3. Wool throw $18.00 — cumulative $78.00 — does not fit
4. Desk clock $15.00 — cumulative $93.00 — does not fit

The full wishlist ($93.00) does fit in the **term** remaining $172.25, with $79.25 left. Planned prices are not payments.

## Test checklist for Gamer Grok

1. **Parse.** `python3 validate_kit.py` from this folder. Expect `VALIDATION: PASS`. The kit root is an array of 10 objects.
2. **Schema.** Each object has only `id`, `name`, `status`, `price_usd`, `order_number`, `for_machine`, in that order. Status is one of `owned`, `ordered`, `planned`.
3. **Load.** Point the inventory loader at this file the same way it reads `res://data/dorm_items.json` (array → catalog keyed by `id`). A missing image must not block loading; show the placeholder card.
4. **Count.** 10 items: 4 owned, 2 ordered, 4 planned.
5. **Budget math.** Weekly $55.00 − $18.25 = $36.75 left. Term $220.00 − $47.75 = $172.25 left. Wishlist $93.00. Only wishlist #1 ($32.00) fits this week.
6. **Slot placement.** Owned lamp and mug on `desk`. Owned sketch roll and tide bowl on `shelf`. Both ordered items in one `floor` box labeled TW-1042. Planned stool and throw as gold outlines on `floor`. Planned headphones and clock as gold outlines on `desk`. After the box is owned, pencils go to `desk` and the tea tin to `shelf`.
7. **Keepsake.** Tide bowl has `price_usd` null. No coral price tag. No sell action.
8. **Do not replace** `godot_slice/data/dorm_items.json`. This is a handoff test catalog only.
