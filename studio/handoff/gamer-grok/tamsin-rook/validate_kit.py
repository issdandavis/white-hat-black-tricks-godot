#!/usr/bin/env python3
"""Validate Tamsin Rook's fictional room kit against godot_slice/data/dorm_items.json schema.
Read-only on the game data file. Writes nothing."""
import json
from pathlib import Path

KIT = Path(__file__).with_name("tamsin-rook_kit.json")
GAME = Path("/workspace/college-hacker-game/godot_slice/data/dorm_items.json")

STATUSES = {"owned", "ordered", "planned"}
SLOTS = {"desk", "pc_case", "shelf", "wall", "floor", "toolbox",
         "pc_case/ram_1", "pc_case/ram_2", "pc_case/m2_1", "pc_case/m2_2",
         "pc_case/gpu", "pc_case/cpu", "pc_case/board", "pc_case/psu"}

# Slot map lives here and in note.md, because dorm_items.json has no slot field.
SLOT_MAP = {
    "tamsin-tidecrest-lamp": "desk",
    "tamsin-marrow-sketch-roll": "shelf",
    "tamsin-brine-mug": "desk",
    "tamsin-tide-bowl": "shelf",
    "tamsin-saltwick-pencils": "floor",          # shipping box TW-1042; later desk
    "tamsin-kelpcrumb-tin": "floor",             # same box TW-1042; later shelf
    "tamsin-pebble-stool": "floor",
    "tamsin-foghorn-headphones": "desk",
    "tamsin-quiltbay-throw": "floor",
    "tamsin-lantern-clock": "desk",
}
LATER_SLOT = {
    "tamsin-saltwick-pencils": "desk",
    "tamsin-kelpcrumb-tin": "shelf",
}
KEEPSAKES = {"tamsin-tide-bowl"}
WISHLIST_RANK = [
    "tamsin-pebble-stool",
    "tamsin-foghorn-headphones",
    "tamsin-quiltbay-throw",
    "tamsin-lantern-clock",
]

WEEKLY_BUDGET = 55.00
TERM_BUDGET = 220.00  # 4-week room fund

def money(n):
    return f"${n:,.2f}"

def main():
    errors = []
    game = json.loads(GAME.read_text())
    kit = json.loads(KIT.read_text())
    if not isinstance(game, list) or not isinstance(kit, list):
        errors.append("root must be a JSON array")
        print("FAIL")
        return 1
    game_keys = []
    for row in game:
        for k in row:
            if k not in game_keys:
                game_keys.append(k)
    print("game schema keys:", game_keys)
    print("game item count:", len(game))

    ids = []
    for i, row in enumerate(kit):
        if not isinstance(row, dict):
            errors.append(f"item {i} is not an object")
            continue
        keys = list(row.keys())
        if keys != game_keys:
            errors.append(f"{row.get('id')} keys {keys} != {game_keys}")
        if row.get("status") not in STATUSES:
            errors.append(f"{row.get('id')} bad status {row.get('status')}")
        price = row.get("price_usd")
        if price is not None and not isinstance(price, (int, float)):
            errors.append(f"{row.get('id')} price_usd not number/null")
        if isinstance(price, (int, float)) and price < 0:
            errors.append(f"{row.get('id')} negative price")
        oid = row.get("id")
        if not isinstance(oid, str) or not oid:
            errors.append(f"item {i} missing id")
        ids.append(oid)
        if oid in KEEPSAKES and price is not None:
            errors.append(f"keepsake {oid} must have price_usd null")
        if oid not in SLOT_MAP:
            errors.append(f"{oid} has no slot mapping")
        elif SLOT_MAP[oid] not in SLOTS:
            errors.append(f"{oid} slot {SLOT_MAP[oid]} not in Peyton slots")
    if len(ids) != len(set(ids)):
        errors.append("duplicate ids")

    by_id = {r["id"]: r for r in kit}
    counts = {s: 0 for s in ("owned", "ordered", "planned")}
    for r in kit:
        counts[r["status"]] = counts.get(r["status"], 0) + 1

    def priced_sum(status):
        total = 0.0
        for r in kit:
            if r["status"] == status and r["price_usd"] is not None and r["id"] not in KEEPSAKES:
                total += float(r["price_usd"])
        return round(total, 2)

    owned_paid_earlier = priced_sum("owned")
    ordered_paid = priced_sum("ordered")
    planned_total = priced_sum("planned")
    term_spent = round(owned_paid_earlier + ordered_paid, 2)
    weekly_spent = ordered_paid  # only this week's paid order
    weekly_left = round(WEEKLY_BUDGET - weekly_spent, 2)
    term_left = round(TERM_BUDGET - term_spent, 2)

    # wishlist in rank order
    wish = []
    for rank, iid in enumerate(WISHLIST_RANK, 1):
        row = by_id.get(iid)
        if row is None or row["status"] != "planned":
            errors.append(f"wishlist {iid} missing or not planned")
            continue
        wish.append((rank, iid, float(row["price_usd"])))
    planned_ids = [r["id"] for r in kit if r["status"] == "planned"]
    if planned_ids != WISHLIST_RANK:
        errors.append(f"planned file order {planned_ids} != wishlist rank {WISHLIST_RANK}")

    # shared order box
    orders = {}
    for r in kit:
        if r["status"] == "ordered":
            orders.setdefault(r["order_number"], []).append(r["id"])
    if None in orders:
        errors.append("ordered item missing order_number")

    print("kit item count:", len(kit))
    print("status counts:", counts)
    print("owned priced (paid earlier this term):", money(owned_paid_earlier))
    print("ordered paid this week:", money(ordered_paid))
    print("planned wishlist:", money(planned_total))
    print("weekly budget:", money(WEEKLY_BUDGET))
    print("weekly spent:", money(weekly_spent))
    print("weekly remaining:", money(weekly_left))
    print("term budget:", money(TERM_BUDGET))
    print("term spent:", money(term_spent))
    print("term remaining:", money(term_left))
    print("wishlist fits weekly remaining?", planned_total <= weekly_left)
    running = 0.0
    for rank, iid, price in wish:
        running = round(running + price, 2)
        fits = running <= weekly_left
        print(f"  wish #{rank} {iid} {money(price)} cumulative {money(running)} fits_this_week={fits}")
    print("ordered boxes:", {k: v for k, v in orders.items()})
    print("slots:")
    for iid, slot in SLOT_MAP.items():
        later = LATER_SLOT.get(iid)
        extra = f" -> later {later}" if later else ""
        print(f"  {iid}: {slot}{extra}")

    # expected figures
    expect = {
        "count": 10,
        "owned": 4,
        "ordered": 2,
        "planned": 4,
        "owned_paid": 29.50,
        "ordered_paid": 18.25,
        "planned_total": 93.00,
        "weekly_left": 36.75,
        "term_spent": 47.75,
        "term_left": 172.25,
    }
    got = {
        "count": len(kit),
        "owned": counts["owned"],
        "ordered": counts["ordered"],
        "planned": counts["planned"],
        "owned_paid": owned_paid_earlier,
        "ordered_paid": ordered_paid,
        "planned_total": planned_total,
        "weekly_left": weekly_left,
        "term_spent": term_spent,
        "term_left": term_left,
    }
    for k, v in expect.items():
        if got[k] != v:
            errors.append(f"budget check {k}: got {got[k]} expected {v}")

    if errors:
        print("VALIDATION: FAIL")
        for e in errors:
            print(" -", e)
        return 1
    print("VALIDATION: PASS")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
