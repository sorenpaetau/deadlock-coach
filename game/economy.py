"""Souls and slots: what an upgrade costs a player who holds its component, souls spent per slot and the spending
(investment) step that reaches, the tier prices, the slot counts. Standard library only.

Sources: the game files for prices, components and the step tables (game/catalog.py); the match records for the
upgrade price (calc/record_check.py --upgrades: an upgrade pays the difference over the owned component, the list
price would have spent more souls than the players earned); ontology/mechanics/economy_and_slots.md for the slots.
"""

# The game files' slot names -> the shop's (and the step table's) names.
SLOT_NAME = {"Weapon": "Weapon", "Armor": "Vitality", "Tech": "Spirit"}

# 9 base slots + 3 flex slots (one per enemy Walker killed, the 3rd when all are down) [economy_and_slots.md].
BASE_SLOTS, FLEX_SLOTS = 9, 3


def held_components(item, held, components_of):
    """The held items the shop consumes when `item` is bought: every held item in its component tree, at any
    depth. A held component's own components are not looked at (buying it already consumed them).
    `components_of(x)`: x's direct components; `held`: the items held now (any iterable)."""
    held = set(held)
    out, todo, seen = [], list(components_of(item) or ()), set()
    while todo:
        c = todo.pop(0)
        if c in seen:
            continue
        seen.add(c)
        if c in held:
            out.append(c)
        else:
            todo.extend(components_of(c) or ())
    return out


def upgrade_price(list_price, held_components, cost):
    """Souls a player pays for an item: its list price less the list price of each component they hold, which the
    shop consumes. `held_components`: the held items under it (held_components() finds them at any depth);
    `cost(x)`: a component's list price."""
    return list_price - sum(cost(x) for x in held_components)


def price_for(item, held, components_of, cost):
    """(souls paid, held items consumed) for buying `item` while holding `held`: the one rule for what an upgrade
    costs [record: calc/record_check.py --upgrades: the difference over every held component]."""
    comps = held_components(item, held, components_of)
    return upgrade_price(cost(item), comps, cost), comps


def spent_by_slot(pairs, slots=()):
    """[(slot, souls)] -> {slot: souls spent}; every slot in `slots` is present (0 when nothing was bought)."""
    out = dict.fromkeys(slots, 0)
    for slot, cost in pairs:
        out[slot] = out.get(slot, 0) + cost
    return out


def step_reached(rows, spent):
    """(the last step row whose GoldThreshold the spending reaches or None, the next row or None). `rows`: one slot's
    step table [{GoldThreshold, Bonus}] (catalog.invest[slot])."""
    reached = [r for r in rows if spent >= r["GoldThreshold"]]
    nxt = next((r for r in rows if spent < r["GoldThreshold"]), None)
    return (reached[-1] if reached else None), nxt


def investment_bonus(rows, spent, interpolate=False):
    """The step bonus for `spent` souls in one slot: the bonus of the last threshold reached; with `interpolate`,
    a straight line from it towards the next one (the calculator's INVESTMENT_INTERPOLATE setting, off by default)."""
    bonus, prev_t, prev_b = 0.0, 0, 0.0
    for r in rows:
        t, b = r["GoldThreshold"], float(r["Bonus"])
        if spent >= t:
            bonus, prev_t, prev_b = b, t, b
        else:
            if interpolate and spent > prev_t:
                bonus = prev_b + (b - prev_b) * (spent - prev_t) / (t - prev_t)
            break
    return bonus


def tier_prices(shop):
    """{tier: sorted distinct prices} over the shop items (game-file shop dict)."""
    out = {}
    for it in shop.values():
        out.setdefault(it.get("Tier"), set()).add(it["Cost"])
    return {t: sorted(c) for t, c in sorted(out.items()) if t is not None}
