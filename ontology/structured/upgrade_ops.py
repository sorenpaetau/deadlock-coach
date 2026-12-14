"""How an ability upgrade entry changes a card field and its scaling coefficients.

ability-cards.json `Upgrades[i][Field]` is either a number (added to the value) or a dict:
`{"Value": v, "Multiply": true?, "Scale": {"Type": t, "Value": k, "Multiply": true?}}`.
The value and each scale carry their own operation [file]:
- `Multiply` on the entry: value x v, otherwise value + v (Baba's Brew T3 DamagePerSecond x1.3333,
  Lash Ground Strike T3 StompDamagePerMeterPrimary x2.2);
- `Multiply` on a scale: coefficient x k, otherwise coefficient + k (Brew T3 spirit x1.3333, Apollo
  Flawless Advance T3 PerfectDamage spirit x1.15 while its value adds 65; Lash adds 0.04; Drifter, Billy
  and Viscous use melee x0 to retire light-melee scaling).
An additive scale is read as a delta on the base coefficient [inferred: timers.md section 1, sandbox test 2].
calc/deadlock_calc.py applies the same operations; ontology/structured/test_interactions.py checks that both agree.
"""
import re


def number(val):
    """A card value as a float (dict `Value`, strings with a unit suffix), or None."""
    val = val.get("Value") if isinstance(val, dict) else val
    if isinstance(val, str):
        val = re.sub(r"[^\d.\-]", "", val)
        return float(val) if val not in ("", "-", ".") else None
    return val if isinstance(val, (int, float)) and not isinstance(val, bool) else None


def scales(val):
    """The Scale entries of a card value, always a list."""
    sc = val.get("Scale") if isinstance(val, dict) else None
    return sc if isinstance(sc, list) else [sc] if sc else []


def apply(value, coeffs, entry):
    """One upgrade entry applied to (value, {scale type: coefficient}). Returns new copies."""
    coeffs = dict(coeffs)
    v = number(entry)
    if v is not None:
        value = (value or 0) * v if isinstance(entry, dict) and entry.get("Multiply") else (value or 0) + v
    for sc in scales(entry):
        t, k = sc.get("Type"), number(sc.get("Value")) or 0
        if not t:
            continue
        coeffs[t] = coeffs.get(t, 0) * k if sc.get("Multiply") else coeffs.get(t, 0) + k
    return value, coeffs


def describe(entry):
    """The operations of one upgrade entry for the entities `upgrades.changes` list:
    {"delta": v, "op": "multiply"?, "scale": {"type", "coefficient", "op"?}?}. A x0 scale is kept."""
    out = {"delta": entry.get("Value") if isinstance(entry, dict) else entry}
    if isinstance(entry, dict) and entry.get("Multiply"):
        out["op"] = "multiply"
    for sc in scales(entry):
        if not sc.get("Type"):
            continue
        if sc.get("Multiply"):
            out["scale"] = {"type": sc["Type"], "coefficient": sc.get("Value") or 0, "op": "multiply"}
        elif sc.get("Value"):
            out["scale"] = {"type": sc["Type"], "coefficient": sc["Value"]}
        break
    return out


def value_at(base_entry, upgrades, field, tier, keep=None):
    """Value and coefficients of `field` after upgrades 1..tier. `base_entry` is the ability-data or card
    value at base; `keep(type)` selects which scale types count as coefficients (all with a value by default)."""
    keep = keep or (lambda t: True)
    value = number(base_entry)
    coeffs = {sc["Type"]: number(sc.get("Value")) for sc in scales(base_entry)
              if sc.get("Type") and number(sc.get("Value")) and keep(sc["Type"])}
    for up in upgrades[:tier]:
        if field in up:
            entry = up[field]
            if isinstance(entry, dict):
                entry = {**entry, "Scale": [s for s in scales(entry) if keep(s.get("Type"))]}
            value, coeffs = apply(value, coeffs, entry)
    return value, coeffs
