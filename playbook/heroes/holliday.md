# Holliday playbook (opinion layer)

What two Holliday players say about playing and itemizing Holliday, with their reasons. This is **opinion**, not fact:
the facts live in `ontology/heroes/holliday.md`, `out/items.md` and `ontology/mechanics/*.md`, and every number below
was checked against them ("Checkable facts" in each entry). Read each entry as "a player thinks X because Y, under
conditions Z". Sources: `[holliday-midlock]` (Midlock commenting a replay of his own Holliday game; he says Holliday is
one of his least-played heroes; no rank stated) and `[holliday-lomein]` (raw gameplay of the streamer Lomein with
voice chat, almost no explanation; it contributed very little). Both are from before the 2026-11-26 patch or undated,
so treat numbers and item choices as possibly stale.

## Concepts

- **Poke**: chip damage from range at low risk.
- **Skill order / first point**: which ability gets the first upgrade point.
- **Charges**: abilities that store several uses (Powder Keg has 2). Charge items (Extra Charge, Rapid Recharge,
  Recharging Rush) add charges or refill them.
- **Knock-up / mini stun**: Powder Keg launches enemies into the air briefly; while airborne they cannot act normally.
- **Pick**: killing one isolated enemy before a fight.
- **Hybrid support**: a hero that deals some damage but mainly sets up kills for others (here: pulls and knock-ups).
- **Fall off**: becoming relatively weaker as the game goes on.
- **Greens / guardian investments**: Vitality (green) items; "investments" means souls spent per item category, which
  give bonuses at thresholds.
- **Waste their resources**: bait out enemy cooldowns and ultimates on you, then escape.
- **Urn / walker / mid boss**: map objectives (Soul Urn delivery, lane Walkers, Mid Boss).
- **Solo-farming carry**: an enemy damage dealer quietly taking camps alone to get rich.

## Laning and ability order

### Crackshot first (instead of Powder Keg)
- **Claim**: He used to put the first point in Powder Keg; now he starts with Crackshot.
- **Reason**: Crackshot got easier to land in a recent update. Against a short-range hero like Graves, Holliday can
  just poke from range, and Crackshot's bonus ignores damage falloff.
- **Applies when**: especially against close-range laners (Graves). **Does not apply when**: not stated.
- **Checkable facts**: Crackshot ignores range damage falloff: matches (`ontology/heroes/holliday.md`, Crackshot text).
  Graves is a close-range hero: matches (`ontology/heroes/graves.md`: full gun damage only to 7.6 m, 45th of 45).
  Recent change making Crackshot easier to land: not in our pages.
- **Source**: `[holliday-midlock: laning]` Midlock, 2026-05-18, rank not stated; pre-patch.

### Crackshot in lane: minions or heroes, depending on their push
- **Claim**: In lane you choose between using Crackshot to clear minions or to damage the enemy laners, depending on how
  hard they are pushing.
- **Reason**: If they push hard, the wave is the problem; otherwise the hero damage is worth more. (Our pages add a
  reason he does not give: Crackshot's cooldown halves on NPC hits, so the minion use is cheap.)
- **Applies when**: laning. **Does not apply when**: not stated.
- **Checkable facts**: Crackshot scales with spirit power: matches (Damage 55 + 0.9 x SP). Powder Keg scales with spirit:
  matches (Impact 40 + 0.525 x SP, burn 13.3/s + 0.175 x SP).
- **Source**: `[holliday-midlock: laning]` Midlock, 2026-05-18, rank not stated; pre-patch.

### Throwing Powder Keg: jump and throw from the air
- **Claim**: Press the ability, then throw while jumping or in the air. Close to an enemy the barrel has a slight
  lock-on; farther away aim upward, as it drops. You can also roll it along the ground.
- **Reason**: How the throw behaves (his description).
- **Applies when**: always. **Does not apply when**: not stated.
- **Checkable facts**: Barrel lock-on and arc: not in our pages. The barrel can be detonated early by shooting it or by
  another barrel: in our pages (he tries to "detonate the barrel" once).
- **Source**: `[holliday-midlock: barrels]` Midlock, 2026-05-18, rank not stated; pre-patch.

### Follow the barrel's knock-up with a headshot or the lasso
- **Claim**: A barrel hit from the air lifts the enemy briefly (like Lash's Ground Strike). Use that moment for a
  headshot (Crackshot) or your ultimate.
- **Reason**: An airborne target is easy to hit and cannot respond; "use every crumb of advantage" from small stuns.
- **Applies when**: barrel lands. **Does not apply when**: not stated.
- **Checkable facts**: Powder Keg applies a knock-up: matches (`holliday.md`, effects: Displacement, knock up).
- **Source**: `[holliday-midlock: barrels]` Midlock, 2026-05-18, rank not stated; pre-patch.

### Bounce Pad engages, and scooping low enemies out of cover
- **Claim**: Bounce in and land on enemies for damage, but check what you land into. Low-health enemies hiding behind
  cover are perfect targets: bounce over and "scoop them out". Use Spirit Lasso to pull an aggressive enemy back under
  your guardian, or "kidnap" them toward your team.
- **Reason**: The landing explosion damages nearby enemies; the lasso pulls and stuns, so you can drag them where your
  guardian or teammates kill them.
- **Applies when**: target low, behind cover; enemy overextended near your guardian. **Does not apply when**: higher
  ranks, where enemies keep moving and are harder to lasso cleanly.
- **Checkable facts**: Bounce Pad landing explosion damages nearby enemies (Stomp 60 + 0.372 x SP): matches. Spirit
  Lasso pulls and stuns, range 20 m, 2.25 s: matches (`holliday.md`).
- **Source**: `[holliday-midlock: lane fights]` Midlock, 2026-05-18, rank not stated; pre-patch.

### Bounce Pad then Lasso; check the map before pulling
- **Claim**: Keep a bounce pad ready for fights. Look at the minimap before pulling someone with the lasso.
- **Reason**: Using a Bounce Pad extends the lasso. Pulling an enemy toward where you think your team is fails if your
  team has left (he pulled toward nobody).
- **Applies when**: ultimate fights. **Does not apply when**: not stated.
- **Checkable facts**: Bounce Pad extends Spirit Lasso by 1.25 s: matches (`holliday.md`, "Extended Duration from Bounce
  Pad 1.25s").
- **Source**: `[holliday-midlock: ultimate]` Midlock, 2026-05-18, rank not stated; pre-patch.

### Bounce Pads work for enemies too
- **Claim**: When chased, drop a barrel next to your bounce pad, since the chasers will use the pad, and you stun them.
  Do not put pads deep toward the enemy base: they can use them to escape.
- **Reason**: The pad launches any hero, enemy included.
- **Applies when**: placing pads. **Does not apply when**: not stated.
- **Checkable facts**: Bounce Pad "launches any hero": matches (`holliday.md`). Allies also get the landing damage
  explosion: not in our pages (the T2 move-speed bonus is the only ally effect on the card).
- **Source**: `[holliday-midlock: bounce pad]` Midlock, 2026-05-18, rank not stated; pre-patch.

## Items

### Early spirit items, then charges, then gun items around 20 minutes
- **Claim**: Early he starts with spirit (Extra Spirit, Extra Charge, Improved Spirit, Mystic Burst), then Rapid
  Recharge and the Spirit investment, and only near the 20-minute mark Headhunter and Recharging Rush.
- **Reason**: Spirit first is "safer"; both Crackshot and Powder Keg scale with spirit, and an extra Powder Keg charge
  means more barrels.
- **Applies when**: his default. **Does not apply when**: he also names a gun-first variant (see "Where sources
  disagree").
- **Checkable facts**: Powder Keg has 2 charges: matches (`holliday.md`). Extra Charge adds one max charge and +7 spirit
  power for charged abilities: in our pages (`out/items.md`). Rapid Recharge: +2 charges, 30% faster charges, 14%
  cooldown reduction and +14 spirit power for charged abilities: in our pages. Crackshot and Powder Keg scale with
  spirit: matches.
- **Source**: `[holliday-midlock: build]` Midlock, 2026-05-18, rank not stated; pre-patch.

### Recharging Rush on Holliday
- **Claim**: He likes Recharging Rush on Holliday ("like the new Trophy Collector" to him) but is not sure whether it
  also refills Bounce Pad.
- **Reason**: Dealing enough gun damage refills a charge of every charged ability, so more barrels in a fight.
- **Applies when**: from about 20 minutes, when Holliday's gun hits hard enough. **Does not apply when**: not stated.
- **Checkable facts**: Recharging Rush refills a charge of each charged ability after 200 weapon damage within 3.5 s,
  cooldown 25 s: in our pages (`out/items.md`). Whether Bounce Pad counts as a charged ability: not in our pages (its
  card lists 1 charge with 3.5 s between charges, `holliday.md`).
- **Source**: `[holliday-midlock: build]` Midlock, 2026-05-18, rank not stated; pre-patch.

### Stamina Mastery and Restorative Locket when the lane goes badly
- **Claim**: If you are struggling, go into Vitality: Stamina Mastery (always useful on her), Restorative Locket.
  If you are a bit ahead, go into investments instead (gun and spirit).
- **Reason**: Stamina is how Holliday escapes ("that's why you want the stamina mastery always"); the Locket heals and
  gives stamina back.
- **Applies when**: behind / early lane lost. **Does not apply when**: ahead.
- **Checkable facts**: Holliday has only 2 stamina charges (37th of 45): in our pages (`holliday.md`), supports the
  claim. Stamina Mastery +2 stamina, +18% recovery: matches "more stamina". Restorative Locket restores up to 3
  stamina and heals: matches (`out/items.md`).
- **Source**: `[holliday-midlock: build]` Midlock, 2026-05-18, rank not stated; pre-patch.

### Indomitable: dip in, eat their crowd control, dip out
- **Claim**: Rush Indomitable. Go in, let the enemy waste their stun or ultimate on you, do some damage, then leave. It
  blocked a Seven stun in his game.
- **Reason**: Being CC'd is the worst thing for heroes like Holliday, Lash or Celeste; Indomitable absorbs the next
  stun, so the enemy burns cooldowns for nothing. Like Sinclair, Holliday wins by wasting enemy resources.
- **Applies when**: enemies have big stuns. **Does not apply when**: not stated.
- **Checkable facts**: Indomitable blocks the next Stun / Chain / Immobilize / Sleep / Silence / Fear: matches
  (`removal_and_immunity.md`, via `holliday.md` effects section). Seven's ultimate stun: not checked.
- **Source**: `[holliday-midlock: build]` Midlock, 2026-05-18, rank not stated; pre-patch.

### Slowing Hex and Focus Lens late, unless the enemy has Dispel Magic
- **Claim**: Around 24 minutes, with investments done, he buys Slowing Hex to secure kills more easily ("always good"
  unless they have Dispel Magic); Focus Lens if nobody builds Dispel Magic; Mystic Reverb as an alternative to
  Indomitable.
- **Reason**: Slowing Hex holds a target in place for the kill; Dispel Magic removes both Slowing Hex and Focus
  Lens's silence, so they lose value against it.
- **Applies when**: late, no enemy Dispel Magic. **Does not apply when**: enemy has Dispel Magic.
- **Checkable facts**: Dispel Magic purges all non-ultimate negative effects on the user: matches
  (`removal_and_immunity.md`), so it does remove the Slowing Hex slow and the Focus Lens silence [inferred]. Slowing
  Hex: 16% slow, -26% dash distance, silences movement items, 3.5 s: in our pages.
- **Source**: `[holliday-midlock: build]` Midlock, 2026-05-18, rank not stated; pre-patch.

### Slowing Hex against mobile enemies
- **Claim**: The enemies were hard to kill because they had so much mobility, so he bought Slowing Hex.
- **Reason**: Mobility lets targets escape; Slowing Hex cuts dash distance and silences movement abilities.
- **Applies when**: mobile enemy team (Drifter here). **Does not apply when**: not stated.
- **Checkable facts**: Slowing Hex silences movement-based items and abilities and cuts dash distance 26%: matches
  (`out/items.md`).
- **Source**: `[holliday-lomein]` Deadlock The Goat channel (Lomein gameplay), date unknown, rank not stated.

## Role and power curve

### Holliday is a hybrid support / pick hero, not a carry
- **Claim**: People go wrong playing Holliday as a carry. She is a hybrid support: dip in, do damage, get a pick,
  dip out, similar to Lash or Sinclair. She can carry in low ranks, not high.
- **Reason**: Her kit is about pulls, knock-ups and waste-their-resources plays rather than sustained damage.
- **Applies when**: higher ranks. **Does not apply when**: low ranks or a huge lead.
- **Checkable facts**: Holliday's damage label is "hybrid" (51% of mid damage from abilities): matches (`holliday.md`).
  Base sustained gun DPS 24.1, 41st of 45: in our pages, consistent with "not a gun carry".
- **Source**: `[holliday-midlock: role]` Midlock, 2026-05-18, rank not stated; pre-patch.

### She falls off after about 20 minutes unless far ahead
- **Claim**: Past 20 minutes Holliday is "a bit meh" unless she has a big lead; then he turns to cooldown items
  (Superior Cooldown) for the 25-30 minute game.
- **Reason**: Not given in mechanics beyond "you want cooldowns" in long games.
- **Applies when**: even games past 20 minutes. **Does not apply when**: big lead.
- **Checkable facts**: Fall-off: not in our pages (her per-boon bullet growth, +1.05, is large; nothing in our pages
  shows a fall-off). Superior Cooldown: 20% ability cooldown reduction: in our pages.
- **Source**: `[holliday-midlock: role]` Midlock, 2026-05-18, rank not stated; pre-patch.

## General lessons (macro, not Holliday-specific)

From the same Holliday videos; they apply to any hero.

### Never trade a walker for the urn
- **Claim**: Contest the urn when you can, but if the enemy is doing the urn, do not lose a walker for it.
- **Reason**: A destroyed walker gives the enemy a lot of souls (and they lose that swing if they fail the push).
  Stopping a walker push and killing both attackers is "a huge switch-up".
- **Applies when**: urn and walker pressure at the same time. **Does not apply when**: not stated.
- **Checkable facts**: Walker bounty 6,000 / 9,000 / 12,000 for the 1st / 2nd / 3rd walker lost: matches "a lot of
  souls" (`macro.md`). Urn reward 250 + 70/min + 35% runner bonus (about 1,300 + 35% at 15:00): in our pages; so the
  walker is worth several urns [inferred].
- **Source**: `[holliday-midlock: macro]` Midlock, 2026-05-18, rank not stated; pre-patch.

### Do not let an enemy carry solo-farm your side camps
- **Claim**: Go and stop an enemy carry (Wraith here) farming side tier-3 camps alone; most players are not bold enough.
- **Reason**: A carry left alone gets rich; killing them there also pays a big soul bag (a 1,000 bag here).
- **Applies when**: carry alone in the jungle. **Does not apply when**: not stated.
- **Checkable facts**: Unsecured neutral souls drop as a soul bag on death (needs a heavy melee to pick up): matches
  (`macro.md`).
- **Source**: `[holliday-midlock: macro]` Midlock, 2026-05-18, rank not stated; pre-patch.

### Delay the enemy's Mid Boss from the mid lane
- **Claim**: When the enemy goes for Mid Boss, intercept them in mid lane and hold them off to buy time.
- **Reason**: Buying time stalls their objective until your team can answer.
- **Applies when**: enemy starts Mid Boss. **Does not apply when**: not stated.
- **Checkable facts**: none.
- **Source**: `[holliday-midlock: macro]` Midlock, 2026-05-18, rank not stated; pre-patch.

### Skip a Rift you cannot win
- **Claim**: "Rift isn't an option" when the enemy has many ultimates up; do not throw the game for it; split to
  lanes instead.
- **Reason**: Many enemy ultimates make the fight unwinnable.
- **Applies when**: enemy ultimates up. **Does not apply when**: not stated.
- **Checkable facts**: none.
- **Source**: `[holliday-lomein]` Deadlock The Goat channel (Lomein gameplay), date unknown, rank not stated.

## Where sources disagree

- **Gun-first vs spirit-first (inside one source).** Early in the video `[holliday-midlock]` says his favourite combo is
  Headshot Booster first, into Recharging Rush; a minute later he says he always starts with spirit and only goes
  Headhunter + Recharging Rush near 20 minutes. Both are kept; the second is what he actually does in the replay.
- **Indomitable vs Mystic Reverb.** `[holliday-midlock]` rushes Indomitable but names Mystic Reverb as an alternative
  without saying when to prefer it.
- **Rift decision.** `[holliday-lomein]` skips the Rift when the enemy has many ultimates; this agrees with
  `[roaming-natan]` on the Calico page ("can we win this fight?").

## Disagrees with the game files

Nothing in these sources contradicts our pages. Open points:
- Whether Bounce Pad (1 charge on its card) is refilled by Recharging Rush.
- Whether allies who use a Bounce Pad also cause the landing explosion (source suggests yes; card is not explicit).

## Bare recommendations (no reason given)

- If you have trouble landing barrels, Mystic Expansion helps (larger radius / range). `[holliday-midlock: build]`
- Trophy Collector plus Stamina Mastery could be "the meta" in Holliday's greens. `[holliday-midlock: build]`
- Superior Cooldown in 25-30 minute games ("you want cooldowns"). `[holliday-midlock: build]`
- Smash crates during downtime in lane. `[holliday-midlock: laning]`
- Use the map's curtains ("the veil") as cover: enemies cannot see through them, but you can shoot through.
  `[holliday-midlock: fights]` (not in our pages)
- Tanky bruisers (Warden, Shiv, Abrams) are strong at the moment; games with two of them are easier to win.
  `[holliday-midlock: meta]`
- Lane draft matters: do not insist on laning with your duo partner if the matchup is bad. `[holliday-midlock: laning]`
- Alchemical Fire ("off fire" in the captions, mapping uncertain) as "good utility"; Sharpshooter considered.
  `[holliday-lomein]`
- Compress Cooldown and Superior Duration as later buys. `[holliday-lomein]`

## Gaps

- The Lomein source is almost entirely voice chat and banter; little explains why. A better Holliday source (high-rank
  guide with reasons) would help.
- Skill order beyond the first point is not given by either source.
