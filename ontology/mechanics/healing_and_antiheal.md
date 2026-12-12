# Healing and anti-heal

Game build 6913. Tags: `[file]` = stat card or ability-data field; `[text]` = tooltip or dated patch note;
`[inferred]` = my reading. Numbers are base values from `out/items.md` / `out/heroes/*.md` stat cards.

## Global rules

- **No global healing penalty any more.** Patch 2026-01-30 removed the global 40% healing reduction `[text]`.
- Bullet and Spirit lifesteal **diminish** when stacked (2024-10-10, 2025-04-04) `[text]`. The formula isn't
  given.
- Heroes have per-hero lifesteal effectiveness fields `HeroBulletLifestealEffectiveness` /
  `HeroSpiritLifestealEffectiveness` in `hero-data.json` `[file]`. Most are 1.0; Rat King is 0.75.
- Unstoppable does **not** block anti-heal (2025-01-12) `[text]`.
- Leech "Reduces the effect of enemy applied healing reduction" `[text]`, with no number.
- `BehaviorCanHealPlayers` marks abilities that can heal other players `[file]`: Dynamo Rejuvenating Aurora,
  Kelvin Frost Grenade, McGinnis Medicinal Specter, Nurse Leech Therapy, and Viscous The Cube. This
  under-counts; Nurse Healing Needles and Paige Rallying Charge heal allies per their text.
- Bush regeneration: `modifier_invis_bush` gives 3 HP/s and 0.25% max HP/s (deadlock-api modifiers) `[file]`.
- Healing Tempo: "Does not apply on innate Regen or passive Bullet/Spirit Lifesteals" `[text]`. So the game
  distinguishes "heals" from regen and lifesteal for item triggers.

## Healing reduction (anti-heal)

| source | type | owner | magnitude (incoming healing) | duration | trigger | tag |
|---|---|---|---|---|---|---|
| Toxic Bullets | item (Weapon T3) | | -40% | 4s | bullet build-up bleed | [text] |
| Crippling Headshot | item (Weapon T4) | | -40% | 12s | headshot | [text] |
| Healbane | item (Vitality T2) | | -35% | 8s | any spirit damage | [text] |
| Inhibitor | item (Vitality T4) | | -40% (+ -30% damage penalty) | 5s | bullet build-up | [text] |
| Decay | item (Spirit T3) | | -55% | 12s | targeted cast | [text] |
| Spirit Burn | item (Spirit T4) | | -70% | 7s | 500 spirit damage within 5s | [text] |
| Cheat Death | item (Vitality T4) | self | -60% on yourself | 4.5s | self-drawback | [text] |
| Napalm T3 | hero ability | Infernus | -33% | | | [text] |
| Stalker's Mark T3 | hero ability | Drifter | -40% | | | [text] |
| Consecrating Grenade | hero ability | Venator | -30% (T3: further -20%) | | | [text] |
| Crow Familiar T1 | hero ability | Vindicta | -35% | | | [text] |
| Lethal Venom T2 | hero ability | Vyper | -40% | | | [text] |
| Affliction T3 | hero ability (ult) | Pocket | "Prevents all healing" | | | [text] |
| Itani Lo Sahn | hero ability (ult) | Apollo | healing disabled | | | [file] `HealingDisabled`, ModNoCleanse |
| Leech Therapy | hero ability | Nurse Harrow | drains enemy buffs (not anti-heal itself) | | | [text] |

**Stacking:** nothing in the data says whether two anti-heal sources stack, multiply, or take the strongest
`[inferred: unknown]`. Patch notes list many stat-specific diminishing rules but none for healing reduction.

## Who heals

### Allies (and self)

| source | type | owner | what | tag |
|---|---|---|---|---|
| Rejuvenating Aurora | hero ability | Dynamo | channel heal aura (5s) | [file] CanHealPlayers |
| Frost Grenade | hero ability | Kelvin | heal allies | [file] |
| Frozen Shelter | hero ability (ult) | Kelvin | regen inside dome; T3 purges non-ult debuffs | [text] |
| Medicinal Specter | hero ability | McGinnis | heal zone | [file] |
| Healing Needles | hero ability | Nurse Harrow | ally heal buff | [file] `NurseHealingNeedlesBuff` |
| Leech Therapy | hero ability | Nurse Harrow | heal (CanHealPlayers) | [file] |
| Rallying Charge | hero ability (ult) | Paige | heals allies | [text] |
| Tag Along | hero ability | Rem | heals attached ally | [file] `FamiliarAttachHeal` |
| Kudzu Connection | hero ability | Ivy | replicated healing on tether | [text] |
| Soul Exchange (alt-cast) | hero ability (ult) | Lady Geist | ally swap | [text] |
| The Cube | hero ability | Viscous | ally regen + cleanse T3 | [file] |
| Healing Rite | item (Vitality T1) | | heal over time; dispelled if you take enemy player/objective damage | [text] |
| Healing Nova | item (Vitality T3) | | 325 (+1.25×SP) to self and allies, 18m | [text] |
| Rescue Beam | item (Vitality T3) | | 20% max HP to an ally and yourself; channel 2.5s | [text] |
| Healing Booster | item (Vitality T2) | | +20% outgoing healing | [text] |
| Healing Tempo | item (Vitality T4) | | +25% outgoing healing; heal grants fire rate and move speed | [text] |

### Self only

| source | type | owner | what | tag |
|---|---|---|---|---|
| Siphon Life | hero ability | Abrams | 70% lifesteal on damage dealt | [text] |
| Infernal Resilience | hero ability | Abrams | regen part of damage taken | [text] |
| Leaping Slash, Return to Shadows T3 | hero ability | Calico | heal; ult T3 450 | [text] |
| Flog | hero ability | Lash | 40% lifesteal | [text] |
| Life Drain | hero ability | Lady Geist | 100% drain | [text] |
| Scorn | hero ability | Mo & Krill | heal 1.3× of damage | [text] |
| Combo T1 | hero ability (ult) | Mo & Krill | lifesteal | [text] |
| Crimson Slash | hero ability | Yamato | heal per hero hit | [text] |
| Go For The Throat / Lycan | hero ability | Silver | heal | [text] |
| Last Stand | hero ability (ult) | Warden | 70% lifesteal | [text] |
| Jumpstart, Pain Battery T3 | hero ability | Victor | heal | [text] |
| Rake | hero ability | Mina | heal per kill | [text] |
| Bloodscent T2 | hero ability | Drifter | heal | [text] |
| Stone Form | hero ability | Ivy | 6% max HP | [text] |
| Uppercut T3, Hyper Beam T3 | hero ability | Bebop | heal; 65% lifesteal | [text] |
| Afterburn T2 / Napalm T2 | hero ability | Infernus | lifesteal | [text] |
| Flawless Advance T1 | hero ability | Apollo | heal | [text] |
| Chimera T2 | hero ability | Deadman Danny | heal | [text] |
| Jar of Dead T1 | hero ability | Graves | heal | [text] |
| Light Eater | hero ability | Celeste | spirit lifesteal | [text] |
| Restorative Shot | item (Weapon T1) | | next bullet heals 50 (heroes) / 20 (NPC) | [text] |
| Melee Lifesteal | item (Vitality T1) | | 100 on melee | [text] |
| Lifestrike | item (Vitality T3) | | 120 + 35% of melee damage | [text] |
| Bullet Lifesteal | item (Vitality T2) | | 15% | [file] |
| Spirit Lifesteal | item (Vitality T2) | | 15% | [file] |
| Leech | item (Vitality T4) | | 30% bullet + 30% spirit lifesteal | [file] |
| Vampiric Burst | item (Vitality T4) | | 75% bullet lifesteal for 5s | [text] |
| Infuser | item (Vitality T4) | | 75% spirit lifesteal for 7s | [text] |
| Fury Trance | item (Vitality T3) | | lifesteal burst; silences yourself | [text] |
| Spirit Shredder / Spirit Rend | item (Weapon T2/T3) | | 10% spirit lifesteal vs the debuffed target, for you and allies | [text] |
| Siphon Bullets | item (Weapon T4) | | steal 2.5% max HP per hit, returned after 17s | [text] |
| Healbane | item (Vitality T2) | | heal 170 on a kill under the debuff | [text] |
| Rebuttal | item (Vitality T1) | | heal = damage parried | [text] |
| Restorative Locket | item (Vitality T2) | | 16/stack, 25 stacks, from enemy ability casts nearby | [text] |
| Radiant Regeneration | item (Spirit T3) | | 40 per ability cast + regen | [text] |
| Mystic Regeneration | item (Spirit T1) | | 4 HP/s for 7s | [file] |
| Veil Walker | item (Vitality T3) | | 85 on walking through a veil | [text] |
| Extra Regen, Battle Vest, Enchanter's Emblem, Juggernaut | items | | flat regen / out-of-combat regen | [file] |
| Dispel Magic | item (Vitality T3) | | 250 heal if it removed something | [text] |

## Not in the game files

1. **How healing reductions stack** (strongest-only, multiplicative, additive with cap). This matters for
   "do I need a second anti-heal".
2. **How much Leech reduces enemy anti-heal.**
3. Whether anti-heal reduces **lifesteal**, **regen**, **barriers** and **Rescue Beam / Healing Nova**
   equally. The data only says "Incoming Healing". Healing Tempo's text implies regen and lifesteal are
   categorized separately.
4. The lifesteal diminishing formula (patch notes say diminishing, no curve).
5. Whether Dispel Magic / Unstoppable can remove anti-heal debuffs (Toxic Bullets, Decay, Spirit Burn,
   Healbane). Unstoppable can't (patch 2025-01-12); Dispel Magic is unknown.
6. Exact heal numbers for hero abilities. These are in `out/heroes/*.md` stat cards; this page lists the
   sources, not all values.
