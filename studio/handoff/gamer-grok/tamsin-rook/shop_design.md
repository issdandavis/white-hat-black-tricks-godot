# Inventory and shop design refinement

For: Gamer Grok (engine owner). Design only. No code, and nothing in `godot_slice/`.
Test catalog: `tamsin-rook_kit.json` (Tamsin Rook, fictional). Schema: root array; fields `id`, `name`, `status`, `price_usd`, `order_number`, `for_machine`.
Visual rules: Peyton's `docs/research/dorm_purchase_props_spec.md`.

Currency on screen is the in-game `$`. Do not mix this room fund with academy credits or Favors.

## 1. Item categories

The data file has no `category` field. Do not add one to the JSON. Keep a small side table in the shop UI (id → category) so the loader stays compatible. For Tamsin's kit:

| Category | What it is | Tamsin examples | Sellable? |
|---|---|---|---|
| Tech | Devices and audio she uses to study or listen | Foghorn closed-back headphones | Yes, if she owns it and it is not a keepsake |
| Furniture | Things that change the room | Pebble & Plank drafting stool; Quiltbay wool throw; Tidecrest clamp lamp | Yes, owned non-keepsakes |
| Study | Tools for class and drawing | Marrow & Co. canvas sketch roll; Saltwick graphite pencil set; Lantern Row desk clock | Yes |
| Food or consumables | Things used up | Kelp & Crumb tea tin | Yes, but a used-up tin cannot be returned (see edge cases) |
| Keepsakes / not for sale | Personal, never sold | Grandmother's tide bowl | **Never** |

Category chips on the shop: All, Tech, Furniture, Study, Food, Keepsakes. The Keepsakes chip is view-only. It has no Add to cart and no Sell.

## 2. How price and budget show

Use one budget strip, always visible in inventory and shop:

`Room fund $55.00   Spent this week $18.25   Left $36.75`

Definitions for this kit:

- **Room fund** = the weekly budget, $55.00. A term toggle can show the 4-week fund $220.00. Default is weekly.
- **Spent** = paid amounts only. This week that is the ordered pair on TW-1042: $11.00 + $7.25 = $18.25. Owned items paid in earlier weeks count toward the term spent ($29.50 + $18.25 = $47.75), not toward this week's spent.
- **Left** = fund − spent. Weekly left $36.75. Term left $220.00 − $47.75 = $172.25.
- **Planned / wishlist** is not subtracted until she confirms a purchase. Show it as a separate line: `Wishlist $93.00`.
- A null `price_usd` (the tide bowl) is not $0 in the ledger. Show "Not for sale" and skip it in sums. The existing `price_of()` in `unpacking.gd` turns null into 0.0 for display math; the shop must not treat that 0 as a sell price.

**Running total** is the cart: sum of `price_usd` for cart lines. Label it `Cart`.

**Remaining after cart** = Left − Cart. If that is negative, she is over budget.

**Over-budget warning:** if Remaining after cart < 0, show a coral `#FF3D6B` line: `Over budget by $X.XX`. Disable Confirm. Do not block browsing or adding to the cart; let her see the shortfall, then remove a line.

**Room props, Peyton's convention:**

- owned → full prop or image card, lit normally, in its slot. No price tag on the prop.
- ordered → one cardboard box on the `floor` per `order_number`. Label: fictional shop name and short order number, e.g. `Saltwick · TW-1042`. Interact: "Arriving soon."
- planned → empty glowing outline, gold `#FFCC40`, with a hanging coral `#FF3D6B` tag showing `price_usd` and the word "planned." Soft pulse, not flashing.
- keepsake → owned prop, no tag, no "planned" label.

Wishlist rank is the order of planned items in the kit file. On the wall or in the shop list, number them 1–4 in that order.

## 3. Buy flow, step by step

Godot suggestion: one `ShopFlow` state machine. States: `browse`, `compare`, `cart`, `confirm`, `arriving`, `unpack`. Cart is an array of item ids. Do not write the catalog file when she buys; write runtime state (flags) so the handoff JSON stays the starting kit.

### Browse
- Open the shop from the terminal or a shop counter.
- List shop stock that is `planned` for this character, in wishlist rank order, plus any extra fictional stock the designer adds later.
- Each row: name, category, `price_usd`, status.
- Budget strip at the top.
- Actions: select a row, Compare, Add to cart.
- Keepsakes never appear as stock.

### Compare
- Pin up to two items side by side.
- Show name, category, price, slot it would use, and "fits this week's left?" (price ≤ weekly left, ignoring the cart) .
- For Tamsin: stool $32.00 fits weekly left $36.75; headphones $28.00 alone fit, but stool + headphones = $60.00 does not.
- Back returns to browse. Add to cart adds the highlighted item.

### Cart
- Lines with name, price, remove.
- `Cart` running total.
- `Left after cart` = weekly left − cart.
- If negative, over-budget warning and Confirm disabled.
- Empty cart: Confirm disabled, message "Cart is empty."

### Confirm
- Summary: lines, cart total, weekly left before, weekly left after.
- Two buttons: Confirm purchase, Back to cart.
- On confirm:
  - If cart total > weekly left: do not charge. Stay on confirm with the warning.
  - Else: mark each cart item `ordered`, assign one new fictional `order_number` for the whole cart (example pattern `TW-####`). Deduct cart total from weekly left.
  - Clear the cart.
  - Spawn one shipping box on the `floor` for that order number.

### Shipping box arrives
- The box is the ordered visual. Label includes the order number.
- Interact: "Arriving soon."
- A later story beat or a debug "deliver" action changes those items from `ordered` to `owned`. Do not auto-deliver on confirm.

### Unpack to slot
- When status becomes `owned`, the next room sync plays the unbox moment.
- Move each item from the floor box to its real slot (override table first, then prop hint).
- Tamsin: Saltwick pencils → `desk`. Kelp & Crumb tin → `shelf`.
- If several items shared the box, empty the box only when every item in that order is unpacked.
- Save placed ids the same way unpacking already saves `unpacked_ids`, so a reload keeps the room.

## 4. Edge cases

**Can't afford.**
- Add to cart is allowed.
- Confirm is disabled while Left − Cart < 0.
- Copy: `Over budget by $X.XX. Remove something, or wait for next week's room fund.`
- Do not take a negative balance. Do not offer credit.

**Partial wishlist.**
- She can buy wishlist #1 only. Leave the others `planned`, still gold outline + coral tag.
- Recompute wishlist total from items still `planned`.

**Refunds and returns.**
- **Ordered, not delivered:** Cancel order. Remove the floor box if it held only that order. Refund the paid price to Left. Set status back to `planned` (it returns to the wishlist, same rank if it was a wishlist item).
- **Owned, unused, not a consumable:** Return within the fiction of "bring it back to the counter." Remove the prop from its slot. Refund `price_usd` to Left. Set status to `planned`.
- **Consumable already opened** (tea tin after unpack): no return. Message: `This one's already open.`
- **Null price:** nothing to refund.

**Keepsakes never sellable.**
- Tide bowl: owned, `price_usd` null.
- Hide Sell, hide Add to cart, hide price tag.
- If a sell action is triggered anyway, refuse: `This stays.`
- Do not change its status because of shop actions.
- It still counts as an owned prop on the `shelf`.

**Shared order numbers.**
- One box per distinct `order_number`.
- Cancelling one item in a shared box: if the other item is still ordered, keep the box and update its contents. If none remain ordered, remove the box.

**Unknown status.**
- Peyton: treat as planned and log a warning. Same rule here.

**Missing file or bad JSON.**
- Room still loads, slots stay empty, one warning. Do not crash the shop.

## 5. Godot implementation notes

- Catalog type: Array of Dictionaries. Key by `id`.
- Read `status`, `price_usd`, `order_number`. Ignore nothing required; do not require new keys.
- `for_machine` may be null in this kit. Do not assume `hp_pavilion` or `gpu_build`.
- Slot override table (not in JSON):

```
tamsin-tidecrest-lamp        desk
tamsin-marrow-sketch-roll    shelf
tamsin-brine-mug             desk
tamsin-tide-bowl             shelf
tamsin-saltwick-pencils      floor   (box TW-1042) then desk
tamsin-kelpcrumb-tin         floor   (box TW-1042) then shelf
tamsin-pebble-stool          floor
tamsin-foghorn-headphones    desk
tamsin-quiltbay-throw        floor
tamsin-lantern-clock         desk
```

- Colors: outline gold `#FFCC40`, tag coral `#FF3D6B`.
- Budget numbers for the test: weekly fund 55.00, weekly spent 18.25, weekly left 36.75, term fund 220.00, term spent 47.75, term left 172.25, wishlist 93.00.
- Keep this catalog out of public exports, same as the existing dorm data, even though these items are fictional. It sits next to private dorm data in the handoff.
