"""Interaction competency questions, evaluated through the public query functions.

The short expected fragments are regression cases for build 6913, never inputs
to extraction. A changed tooltip or value should prompt review of the case.
"""
from subprocess import list2cmdline

if __package__:
    from . import query
else:
    import query


# Question, function, arguments, required answer fragments, forbidden fragments.
CASES = [
    ("Is Binding Word an ultimate, and when does it silence?", query.ability, ("Binding Word",),
     ("Warden 3 / Binding Word", "after 2.8s for 1.75s", "T3 applies silence"), ("Warden ult",)),
    ("Who gets the Radiant Daggers amplification?", query.ability, ("Radiant Daggers",),
     ("spirit damage amp on self 6%", "up to 6 stacks for 30s"), ("resist shred",)),
    ("What happens to Fixation when Sleep Dagger reaches T2?", query.interaction, ("Sleep Dagger", "Fixation"),
     ("T2 applies fixation stacks", "15 stacks"), ()),
    ("What can reset Grapple Arm?", query.interaction, ("Exploding Uppercut", "Grapple Arm"),
     ("T3 applies cooldown reset", "on hero hit"), ()),
    ("How can Bounce Pad change Spirit Lasso?", query.interaction, ("Bounce Pad", "Spirit Lasso"),
     ("2.25s (+1.25s)", "extended when using Bounce Pad"), ()),
    ("Which damage exception is named during petrification?", query.interaction, ("Petrifying Bola", "Lethal Venom"),
     ("blocks damage except Lethal Venom",), ()),
    ("Who receives Rem's self-casts during Tag Along?", query.ability, ("Tag Along",),
     ("self-casts target the attached ally", "item range on self 35%", "healing on ally and self"), ()),
    ("Which interruptions does Traveler's T3 prevent?", query.ability, ("Traveler",),
     ("damage, stun, root, sleep or movement silence", "T3 blocks interrupt on self", "damage only"), ()),
    ("Who loses healing when Cheat Death triggers?", query.item, ("Cheat Death",),
     ("healing reduction on self 60% for 4.5s",), ("healing reduction on enemy",)),
    ("Which sources reduce an enemy's healing?", query.what_applies, ("healing reduction", "enemy"),
     ("Healbane", "35% for 8s", "Toxic Bullets"), ("Cheat Death",)),
    ("What triggers Healbane's heal and who receives it?", query.item, ("Healbane",),
     ("healing on self 170 HP", "enemy hero dies under its healing reduction"), ()),
    ("Which item effects can address Last Stand's healing?", query.what_answers, ("healing", "Last Stand"),
     ("inferred · Healbane", "spirit damage"), ("Cheat Death", "Cursed Relic")),
    ("What can prevent sleep or remove it automatically?", query.what_answers, ("sleep",),
     ("Unstoppable active blocks sleep", "Indomitable passive removes sleep"), ("Dispel Magic",)),
    ("Can I use Dispel Magic before and after Static Charge detonates?", query.interaction, ("Dispel Magic", "Static Charge"),
     ("3.5s", "confirmed (wiki)", "0.9s", "activation blocked"), ()),
    ("Does Dispel Magic cover Pocket's Affliction?", query.interaction, ("Dispel Magic", "Affliction"),
     ("excluded ultimate",), ("by rule",)),
    ("Does Divine Barrier remove Binding Word's silence?", query.what_answers, ("silence", "Binding Word"),
     ("by rule · Divine Barrier active removes all non-stun debuffs", "Cheat Death"), ()),
    ("Does Dispel Magic remove Knockdown's stun?", query.what_answers, ("stun", "Knockdown"),
     ("not removed (wiki) · Dispel Magic", "the stun itself is not removed"), ("by rule · Dispel Magic",)),
    ("What still gets through Metal Skin from Fixation?", query.interaction, ("Metal Skin", "Fixation"),
     ("gets through (wiki)", "T1 spirit damage still lands"), ()),
    ("Which part of Static Charge scales with Duration Extender?", query.interaction, ("Duration Extender", "Static Charge"),
     ("imbued ability only", "StunDuration (base 0.9)"), ("ShockDelay",)),
    ("Can Mystic Expansion affect both distance and radius?", query.interaction, ("Mystic Expansion", "Static Charge"),
     ("AbilityCastRange (base 15)", "ShockRadius (base 5)"), ()),
    ("Does Echo Shard's non-ultimate rule include Binding Word?", query.interaction, ("Echo Shard", "Binding Word"),
     ("conditional reset", "Warden 3 / Binding Word"), ("excluded ultimate",)),
    ("Can Echo Shard reset Last Stand?", query.interaction, ("Echo Shard", "Last Stand"),
     ("excluded ultimate", "Warden ult / Last Stand"), ("conditional reset",)),
    ("Does the no-cleanse flag matter for Indomitable?", query.interaction, ("Indomitable", "Singularity"),
     ("excluded by no-cleanse flag",), ()),
    ("Do the files establish a cleanse for Storm Cloud's damage ticks?", query.what_answers, ("periodic damage", "Storm Cloud"),
     # Since 2026-12-13 spirit resist answers the spirit damage per tick (inferred); still no cleanse.
     ("periodic damage on enemy", "inferred · Spirit Resilience passive applies spirit resist"),
     ("Dispel Magic", "by rule", "removes")),
    ("Which part of Metal Skin answers Bullet Dance?", query.interaction, ("Metal Skin", "Bullet Dance"),
     ("innate reduces bullet damage on self 12%", "active blocks bullet damage on self for 5s"), ("blocks spirit damage",)),
    ("Does the evidence establish Metal Skin versus Tankbuster?", query.interaction, ("Metal Skin", "Tankbuster"),
     ("Unknown interaction",), ()),
    ("Are Capacitor's two triggers and timers separate?", query.item, ("Capacitor",),
     ("built from Tesla Bullets", "cooldown 40s", "passive cooldown 0.2s", "active applies slow", "passive applies chain lightning"), ()),
    ("Do both heroes and items supply responses in a matchup?", query.matchup, ("Seven", "Haze"),
     ("Smoke Bomb T3 removes non-ultimate debuffs", "Indomitable passive removes stun",
      "Metal Skin active blocks bullet damage"), ()),
]


def check(case):
    _, fn, args, must, must_not = case
    try:
        text = fn(*args)
    except ValueError as exc:
        return [str(exc)]
    return ([f"missing {part!r}" for part in must if part not in text] +
            [f"unexpected {part!r}" for part in must_not if part in text])


def table():
    rows = []
    for case in CASES:
        question, fn, args, must, _ = case
        problems = check(case)
        status = "Review" if problems else "Pass"
        cmd = [fn.__name__, args[0]]
        if len(args) > 1:
            cmd += {query.what_applies: ["--target"], query.what_answers: ["--source"]}.get(fn, [])
            cmd.append(args[1])
        evidence = ", ".join(problems or must)
        rows.append(f"| {status} | {question} | `{list2cmdline(cmd)}` | {evidence} |")
    return [
        "## Interaction questions", "",
        "Run these with `python ontology/structured/query.py` followed by the lookup below. "
        "Pass means the query returned the expected distinctions for build 6913, including explicit unknowns. "
        "It does not certify an interaction in a live match.", "",
        "| Check | Question | Lookup | Answer fragments or discrepancy |",
        "|---|---|---|---|", *rows,
    ]


def cards():
    yield "## Six reference cards"
    yield ""
    yield ("These show base values, the tier that introduces each effect, and one line per upgrade tier "
           "with the changed fields.")
    for fn, names in [(query.hero, ("Celeste", "Haze", "Warden")),
                      (query.item, ("Dispel Magic", "Healbane", "Metal Skin"))]:
        for name in names:
            yield ""
            yield f"### {name}"
            yield ""
            yield "```text"
            yield fn(name)
            yield "```"
