# Mirage: playbook (opinion layer)

What a top Mirage player says while playing, paraphrased, with the reasons he gives. This is opinion, not fact: the
facts live in `ontology/heroes/mirage.md`, `out/items.md` and `ontology/mechanics/*.md`, and every number below is
checked against them. Read each entry as "a strong player thinks this, for this reason, under these conditions";
weigh it, do not obey it. One source: a commentated Eternus ranked game of Zerggy on Mirage, uploaded by the channel
Cursed Apple POVs [mirage-zerggy] (2026-10-07, before the 2026-11-26 patch). It is live stream talk, not a guide:
most of it is banter, so this page is thin. Captions call Dust Devil "tornado" and Djinn's Mark "the Jin" (voice
lines); mapped by context.

Ability names: 1 = Fire Scarabs, 2 = Dust Devil (the tornado), 3 = Djinn's Mark, 4 = Traveler (map teleport).

## Concepts

- **Max an ability**: buy all three upgrade tiers of it.
- **Get away with things**: take risky positions or fights because you have a reliable escape.
- **On-hit effects / procs**: effects that bullets apply when they hit (e.g. Siphon Bullets stealing max HP).
- **Anti-heal**: effects that cut the target's incoming healing.
- **Flex slot**: an extra item slot unlocked by destroying enemy Walkers (see `economy_and_slots.md`).
- **Unspent souls**: souls you can't turn into power because every slot is full.
- **TP**: teleport; here Mirage's ultimate (Traveler), used to reach a far lane or fight.
- **Teamfight comp**: the mix of heroes on a team and how they win a 6v6 fight.

## Kit

### Max Dust Devil
- **Claim**: Max the tornado (Dust Devil).
- **Reason**: a maxed tornado lets you get away with many risky plays on this hero.
- **Applies when**: Mirage generally. **Does not apply when**: not stated.
- **Checkable facts**:
  - T2: -12 s cooldown and +30% bullet evasion: matches (base cooldown 36 s, evasion 30% for 4 s after emerging,
    `ontology/heroes/mirage.md`).
  - T3: recast within 6 s: matches.
- **Source**: [mirage-zerggy] Zerggy (via Cursed Apple POVs), 2026-10-07, Eternus ranked, pre-patch.

### Traveler to catch a wave when poor
- **Claim**: He uses a teleport ("TP", most likely Traveler) to reach a wave he needs because he is behind on souls,
  while noting it is a costly use.
- **Reason**: a far wave is worth souls when you are poor; the ultimate is the fastest way there.
- **Applies when**: behind on farm, nothing to fight for. **Does not apply when**: a fight needs the ultimate soon.
- **Checkable facts**: Traveler teleports to a minimap location after a 3 s wait, gives a 400 barrier, cooldown
  140 s (75 s at T2): matches (`ontology/heroes/mirage.md`). His remark that he can no longer teleport onto a buff:
  not in our pages.
- **Source**: [mirage-zerggy] Zerggy, 2026-10-07, pre-patch.

## Items

### Arcane Surge is worth buying on Mirage (over Suppressor)
- **Claim**: Arcane Surge is worth it on Mirage; asked if it is better than Suppressor, he says yes.
- **Reason**: people forget it also gives one stamina bar and 12% stamina recovery, plus its bonus whenever it
  triggers; late game one extra stamina bar and recovery is worth more than Suppressor's effect for him.
- **Applies when**: late game, Mirage. **Does not apply when**: the enemy relies on gun and you deal enough spirit
  damage for Suppressor to matter [inferred].
- **Checkable facts**:
  - Arcane Surge: +1 stamina, +12% stamina recovery: matches (`out/items.md`, Spirit T2).
  - Its bonus after a dash-jump: matches (next ability within 7 s gets +12% range, +15% duration, +20 spirit power).
  - Suppressor: -28% fire rate on targets you hit with spirit damage: matches (`out/items.md`).
- **Source**: [mirage-zerggy] Zerggy, 2026-10-07, pre-patch.

### Plated Armor against Siphon Bullets
- **Claim**: The enemy has Siphon Bullets, so Plated Armor looks good this game.
- **Reason**: implied: Plated Armor can block bullet on-hit effects, and Siphon Bullets is one.
- **Applies when**: enemy gun carries with on-hit items. **Does not apply when**: enemy damage is mostly spirit.
- **Checkable facts**: Plated Armor 50% chance to prevent all on-hit effects and 30% to deflect bullets: matches.
  Siphon Bullets steals max HP per bullet: matches (2.5% hero lifesteal of max HP, 17 s).
- **Source**: [mirage-zerggy] Zerggy, 2026-10-07, pre-patch.

### Anti-heal against a healing Victor
- **Claim**: Against this Victor the team needs anti-heal; he already has Inhibitor. Earlier, he says Healbane would
  have won a fight he lost.
- **Reason**: Victor kept healing through damage.
- **Applies when**: an enemy with heavy self-healing. **Does not apply when**: not stated.
- **Checkable facts**: Inhibitor: -40% incoming healing and -30% outgoing damage on build-up: matches. Healbane:
  -35% incoming healing from your spirit damage: matches (`out/items.md`).
- **Source**: [mirage-zerggy] Zerggy, 2026-10-07, pre-patch.

### Debuff item against a Capacitor Ivy
- **Claim**: His next buys are Toxic Bullets and a debuff item ("debuff", probably Debuff Reducer), because the enemy
  Ivy already has Capacitor.
- **Reason**: Capacitor slows hard and silences movement; shorter debuffs help. The reason for Toxic Bullets is not
  given.
- **Applies when**: enemy with strong debuffs. **Does not apply when**: not stated.
- **Checkable facts**: Capacitor slows (up to 60%, 3 s), blocks stamina and silences movement: matches. Debuff
  Reducer -25% debuff duration: matches. Which "debuff" item he meant: [inferred].
- **Source**: [mirage-zerggy] Zerggy, 2026-10-07, pre-patch.

### Late game: you need a flex slot
- **Claim**: Late, he sits on 15K unspent souls and keeps saying he needs a flex slot.
- **Reason**: all slots are full, so souls can't become power.
- **Applies when**: late game with full slots. **Does not apply when**: not stated.
- **Checkable facts**: flex slots come from killing enemy Walkers (1 per Walker, 3 total; 9 base + 3 flex = 12):
  matches (`economy_and_slots.md`).
- **Source**: [mirage-zerggy] Zerggy, 2026-10-07, pre-patch.

## Matchups and teamfights

### Rat King + Rem + Mirage are very hard to kill late
- **Claim**: Late game, with Rat King and Rem healing, he says the enemy has no way to win a fight against them; they
  would need a lot of AoE damage (he names Pocket), not even Sinclair would be enough.
- **Reason**: constant healing and sustain from Rem and Rat King; only heavy AoE out-damages it.
- **Applies when**: that team comp, late. **Does not apply when**: enemy has heavy AoE or anti-heal.
- **Checkable facts**: none checked (other heroes' kits not read for this page).
- **Source**: [mirage-zerggy] Zerggy, 2026-10-07, pre-patch.

## General lessons (said on a hero page)

### [general] Don't judge a hero by its win rate
- **Claim**: Mirage's (and Venator's) low win rate does not mean the hero is weak.
- **Reason**: many players simply play Mirage badly.
- **Applies when**: reading hero stats. **Does not apply when**: not stated.
- **Checkable facts**: none.
- **Source**: [mirage-zerggy] Zerggy, 2026-10-07, pre-patch.

### [general] A wider map helps Graves
- **Claim**: On the new, more open map Graves should be stronger.
- **Reason**: it is harder to walk into the wave and clear her zombies.
- **Applies when**: the new map. **Does not apply when**: not stated.
- **Checkable facts**: none (map layout not in our pages).
- **Source**: [mirage-zerggy] Zerggy, 2026-10-07, pre-patch.

## Where sources disagree

- Only one source. Within it: none.

## Disagrees with the game files

- None found.

## Bare recommendations

- Headhunter: he notes he does a lot of damage with it. [mirage-zerggy]
- Ricochet: called a big power spike when completed ("so strong right now"). [mirage-zerggy]
- Witchmail and an item captioned "AP rounds" (unclear which item) bought late. [mirage-zerggy]
- Toxic Bullets as a mid-game buy. [mirage-zerggy]
- Crippling Headshot wanted "this game" (reason not given). [mirage-zerggy]
- Box running early, including the tunnel/lagoon boxes. [mirage-zerggy]

## Gaps

- No skill order beyond "max Dust Devil", nothing on Djinn's Mark or Fire Scarabs use, no laning plan, no full build
  order. A Mirage guide would fill this.
