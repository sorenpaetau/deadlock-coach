# Paige: playbook (opinion layer)

What written guides say about playing Paige, paraphrased, with the reasons they give. This is opinion, not fact: the
facts live in `ontology/heroes/paige.md`, `out/items.md` and `ontology/mechanics/*.md`, and every number below is
checked against those pages. Read each entry as "a guide writer thinks this, for this reason, under these
conditions"; weigh it, do not obey it. Sources: a games.gg hero guide by Abdalla [paige-gamesgg] (2026-10-12, says it
reflects the 2026-09-16 update) and a dodge.gg "best build" page [paige-dodge] (2026-03-21). Both predate the
2026-11-26 patch. Neither author states a rank.

**Warning on [paige-dodge]:** its whole ability kit is wrong. It describes a "chronomancer" with Temporal Rift, Chrono
Shift, Time Warp and Stasis Lock; Paige's abilities in the game files are Bookwyrm, Plot Armor, Captivating Read and
Rallying Charge. Every tip, matchup and item reason on that page that leans on those abilities is unusable. Only its
item list (as a bare recommendation) and two kit-independent claims are kept here.

Ability names used here: 1 = Bookwyrm (dragon), 2 = Plot Armor (ally barrier), 3 = Captivating Read (delayed
immobilize zone), 4 = Rallying Charge (map-wide cavalry ultimate). [paige-gamesgg] calls the top upgrade "T5" (5
points); that is our T3.

## Concepts

- **Tier / T1-T3**: an ability upgrade costing 1, 2 or 5 ability points; "T5" in the source = T3 here.
- **Wave clear**: killing a trooper wave quickly.
- **Charges**: an ability with charges can be cast again before the full cooldown; each charge refills on its own timer.
- **CDR (cooldown reduction)**: items that shorten ability cooldowns (Compress Cooldown, Superior Cooldown,
  Transcendent Cooldown).
- **Imbue**: an item that boosts one chosen ability (Compress Cooldown, Duration Extender, Mystic Expansion).
- **Amplification (Rallying Charge)**: the ultimate's damage and heal grow with the distance the knights travel.
- **Pre-cast**: casting a buff before the fight starts rather than in reaction to damage.
- **Anti-heal**: effects that cut the target's incoming healing (Healbane, Spirit Burn, Toxic Bullets...).
- **Pierce**: a bullet that passes through the first target and hits more behind it.

## Kit and skill order

### Bookwyrm T1 first, Captivating Read T1 early; Plot Armor upgrades last
- **Claim**: Order: Bookwyrm T1, Captivating Read T1, Bookwyrm T2, Rallying Charge T1, Captivating Read T2, Bookwyrm
  T3, Rallying Charge T2, Captivating Read T3. Upgrading Plot Armor before Bookwyrm T2 and Captivating Read T1 is a
  common mistake.
- **Reason**: the early upgrades are cooldown cuts on her damage and crowd-control abilities, which pay off faster
  than Plot Armor's bonuses; Bookwyrm carries early wave clear.
- **Applies when**: standard support Paige. **Does not apply when**: not stated.
- **Checkable facts**:
  - Bookwyrm T1 = -12 s cooldown: matches (base 33 s, `ontology/heroes/paige.md`).
  - Captivating Read T1 = -14 s cooldown: matches (base 30 s).
  - Bookwyrm T2 = +1 charge, +2 s trail, +1 m radius: matches.
  - Bookwyrm T3 = +12 m travel, +100 damage, +30 DPS: matches.
  - Captivating Read T2 = +1 s immobilize; T3 = +2 m radius and -18% spirit resist for 6 s: matches.
  - Rallying Charge T1 = +150 heal; T2 = +4 steeds, -45 s cooldown: matches.
  - Plot Armor T1 = +14% fire rate on barrier; T2 = +100 barrier, +2 s: matches.
  - Ability point costs 1/2/5: not in our pages (the hero page says they are assumed).
- **Source**: [paige-gamesgg: skill order, common mistakes] Abdalla, 2026-10-12, rank not stated, pre-patch.

### Use Bookwyrm on every wave
- **Claim**: Use Bookwyrm to clear minion waves; with two charges you should almost always have a dragon ready.
- **Reason**: charges come back on a short timer, so holding them wastes clear.
- **Applies when**: after Bookwyrm T2 (second charge). **Does not apply when**: before T2 she has 1 charge on a
  21-33 s cooldown [inferred].
- **Checkable facts**:
  - 60 contact damage, 30 DPS burning trail for 3 s, 20 m travel, 4 m radius: matches.
  - Base cooldown 33 s; 7 s between charges: matches.
  - Second charge from T2: matches (base charges 1).
- **Source**: [paige-gamesgg: abilities, common mistakes] Abdalla, 2026-10-12, pre-patch.

### Bookwyrm bounces off walls
- **Claim**: When the dragon hits geometry it deflects along the surface, so in tight indoor spaces it can hit enemies
  hiding behind cover.
- **Reason**: stated as a mechanic.
- **Applies when**: corridors, indoor fights. **Does not apply when**: open ground.
- **Checkable facts**: deflection off geometry: not in our pages.
- **Source**: [paige-gamesgg: abilities, pro tips] Abdalla, 2026-10-12, pre-patch.

### Place Captivating Read where enemies are going, not where they are
- **Claim**: Cast the zone ahead of moving enemies.
- **Reason**: it only detonates (damage + immobilize) after a delay, so an enemy standing in it now walks out first.
- **Applies when**: moving targets. **Does not apply when**: the target is already held (e.g. by Vortex Web; see below).
- **Checkable facts**:
  - Slows 36% for 0.5 s, then 90 spirit damage and a 1 s immobilize: matches.
  - 30 m cast range: matches.
  - 1.25 s detonation delay and 7.5 m radius: not in our pages.
- **Source**: [paige-gamesgg: abilities, FAQ] Abdalla, 2026-10-12, pre-patch.

### Pre-cast Plot Armor; self-cast it when no ally needs it
- **Claim**: Cast Plot Armor on whoever is about to take a trade, before the fight; when nobody needs it, put it on
  yourself and trade.
- **Reason**: it is a travelling projectile, not instant, so a reactive cast on a dying ally arrives late. On
  yourself the weapon damage bonus and barrier give you a trading window.
- **Applies when**: always. **Does not apply when**: not stated.
- **Checkable facts**:
  - Barrier 125 (+1.5 x SP) and +25% weapon damage while it holds, 5 s, 28 s cooldown, 35 m range: matches.
  - T3 spreads to 2 more allies: matches (BonusTargets 2); "within 30 m, not changed by range items" and "targets
    Paige if too few allies": not in our pages.
  - Projectile travel time, self-cast, refresh-not-stack: not in our pages.
- **Source**: [paige-gamesgg: abilities, warning, pro tips] Abdalla, 2026-10-12, pre-patch.

### Cast Rallying Charge from far away, and cast it often
- **Claim**: Use the ultimate proactively rather than saving it for a perfect moment, and cast it from a distance.
- **Reason**: damage and healing grow with distance travelled, up to double at 250 m; a cast that hits nothing
  refunds half the cooldown, so a speculative cast is cheap. Holding it forever wastes a 210 s cooldown.
- **Applies when**: any time teamfights or skirmishes are happening across the map. **Does not apply when**: not stated.
- **Checkable facts**:
  - 600 m cast range, 125 damage, 1 s stun, 125 heal, 5 m/s move speed: matches.
  - Max amp 100% at 250 m: matches.
  - Cooldown 210 s, 165 s at T2: matches (210 - 45).
  - T3 = +160 damage, +0.5 s stun, +70% max amp: matches.
  - Refunds half the cooldown: matches as a flag (`RefundHalf`, `channels_and_interrupts.md`); the condition "hits
    no one" is not in our pages (our page ties it to being interrupted).
  - Move speed buff lasts 9 s: not in our pages (card duration 13 s).
  - Paige always receives the ally effect herself: not in our pages.
  - Aim upward to make the knights arc over terrain: not in our pages.
- **Source**: [paige-gamesgg: abilities, common mistakes, pro tips] Abdalla, 2026-10-12, pre-patch.

### Piercing gun: on-hit items proc once; headshot items still work
- **Claim**: Her shots pierce, so Mystic Shot only procs on the first target hit. She does no extra headshot damage,
  but headshot-proc items like Headshot Booster still trigger.
- **Reason**: stated as weapon behaviour.
- **Applies when**: choosing weapon items. **Does not apply when**: not stated.
- **Checkable facts**:
  - No headshot crit: matches (headshot x1.000, hero crit bonus 0%).
  - Mystic Shot is a next-bullet proc: matches (40 +0.9 x SP, 8 s cooldown).
  - Headshot Booster is a flat bonus on a headshot: matches (45, 9 s cooldown); that it procs on Paige: not in our pages.
  - Piercing bullets: not in our pages.
- **Source**: [paige-gamesgg: what Paige does, FAQ] Abdalla, 2026-10-12, pre-patch.

## Items

### Cooldown reduction is the core of the mid game
- **Claim**: Compress Cooldown early mid, then Superior Cooldown; Transcendent Cooldown late as a luxury.
- **Reason**: her value is ability timing, not her gun, so more casts per fight is more value.
- **Applies when**: standard build. **Does not apply when**: not stated.
- **Checkable facts**:
  - Compress Cooldown 18% on one imbued ability (Spirit T2, 1,600): matches; the source calls it general CDR, our
    page says it is an imbue for one ability.
  - Superior Cooldown 20% (Spirit T3, 3,200): matches.
  - Transcendent Cooldown 25% ability and item CDR (Spirit T4, 6,400): matches.
  - Long ultimate cooldown: matches (210 s, 6th longest of 45, "cooldown reduction" lean in the hero page).
- **Source**: [paige-gamesgg: mid game items] Abdalla, 2026-10-12, pre-patch.

### Extra Charge for Bookwyrm
- **Claim**: Extra Charge early, Rapid Recharge mid.
- **Reason**: more Bookwyrm casts for wave clear and poke.
- **Applies when**: Bookwyrm-focused lane. **Does not apply when**: not stated.
- **Checkable facts**:
  - Extra Charge +1 charge, +7 SP for charged abilities (Spirit T1): matches.
  - Rapid Recharge +2 charges, 30% faster charges (Spirit T3): matches.
  - Bookwyrm is a charged ability: matches (1 charge, +1 at T2).
- **Source**: [paige-gamesgg: early, mid game items] Abdalla, 2026-10-12, pre-patch.

### Mystic Expansion / Greater Expansion on Bookwyrm
- **Claim**: Mystic Expansion for extra Bookwyrm range (can be delayed); Greater Expansion late.
- **Reason**: range items stretch both the dragon's radius and its travel distance.
- **Applies when**: Bookwyrm as main damage. **Does not apply when**: not stated.
- **Checkable facts**:
  - Mystic Expansion imbue +20% ability range (Spirit T1): matches.
  - Greater Expansion +30% ability range, text says range and radius (Spirit T3): matches.
  - That range items extend Bookwyrm's travel distance: not in our pages.
- **Source**: [paige-gamesgg: early, late game items, abilities tip] Abdalla, 2026-10-12, pre-patch.

### Trophy Collector, unless the lane is lost
- **Claim**: Sprint Boots into Trophy Collector early; skip it and buy defence if losing lane badly.
- **Reason**: range and rotation speed; it is a greedy buy that only pays if you get kills/assists.
- **Applies when**: even or winning lane. **Does not apply when**: losing lane badly.
- **Checkable facts**:
  - Trophy Collector stacks sprint, ability range and souls per minute on kill/assist (Vitality T2, from Sprint
    Boots): matches (16 souls/min, max 16 stacks).
  - Slot: differs (source lists Sprint Boots and Trophy Collector as Weapon; `out/items.md` has both as Vitality).
- **Source**: [paige-gamesgg: early game items] Abdalla, 2026-10-12, pre-patch.

### Guardian Ward into Divine Barrier
- **Claim**: Grit into Guardian Ward for lane survival; Divine Barrier is the core late defensive item.
- **Reason**: survivability (lane), defensive tool (late).
- **Applies when**: standard. **Does not apply when**: not stated.
- **Checkable facts**:
  - Grit -> Guardian Ward -> Divine Barrier upgrade chain: matches.
  - Guardian Ward: 250 barrier + move speed on a target, 40 m, cooldown halved on allies: matches.
  - Divine Barrier: 600 barrier, removes non-stun debuffs, 55 s: matches.
- **Source**: [paige-gamesgg: early, late game items] Abdalla, 2026-10-12, pre-patch.

### Knockdown and Vortex Web to land Captivating Read and Rallying Charge
- **Claim**: Knockdown is situational but very effective for landing Rallying Charge; Vortex Web before Captivating
  Read bunches enemies so the zone hits several.
- **Reason**: holding enemies in place makes her delayed abilities connect.
- **Applies when**: mid/late fights. **Does not apply when**: not stated.
- **Checkable facts**:
  - Knockdown stuns 0.5 s after 2 s, 45 m range: matches; category differs (source Vitality; `out/items.md` Spirit T3).
  - Vortex Web pulls enemies within 12 m capture radius and slows 28%: matches (Spirit T4).
- **Source**: [paige-gamesgg: mid, late game items, pro tips] Abdalla, 2026-10-12, pre-patch.

### Spirit Burn as the anti-heal
- **Claim**: Spirit Burn replaces Healbane as her anti-heal late.
- **Reason**: not stated beyond "anti-heal".
- **Applies when**: healing enemies. **Does not apply when**: not stated.
- **Checkable facts**:
  - Spirit Burn -70% incoming healing while burning (Spirit T4): matches; it triggers only after 500 spirit damage
    within 5 s, once per 20 s per enemy (not mentioned by the source).
  - Healbane -35% (Vitality T2): matches.
- **Source**: [paige-gamesgg: late game items] Abdalla, 2026-10-12, pre-patch.

### Refresher for a second Rallying Charge
- **Claim**: Refresher is a late situational pick for double ultimate plays.
- **Reason**: a second ultimate right away.
- **Applies when**: late game, ultimate-led fights. **Does not apply when**: not stated.
- **Checkable facts**: Refresher resets all ability cooldowns, 300 s cooldown (Spirit T4): matches.
- **Source**: [paige-gamesgg: late game items] Abdalla, 2026-10-12, pre-patch.

### Situational answers by enemy type
- **Claim**: Disarming Hex vs gun-heavy teams; Silence Wave vs ability-reliant enemies; Counterspell if your timing is
  good; Bullet Resilience / Metal Skin vs gun burst; Spirit Resilience / Spellbreaker vs spirit burst.
- **Reason**: each one answers the named damage type.
- **Applies when**: as named. **Does not apply when**: not stated.
- **Checkable facts**:
  - Disarming Hex disarms 4.25 s, -13% bullet resist: matches.
  - Silence Wave silences 3 s: matches.
  - Counterspell blocks the next ability on a parry: matches.
  - Bullet Resilience 35% bullet resist; Spirit Resilience 30% spirit resist: matches.
  - Metal Skin bullet immunity 5 s; Spellbreaker -65% of the next big spirit hit: matches.
- **Source**: [paige-gamesgg: mid, late game items] Abdalla, 2026-10-12, pre-patch.

## Play style

### Stay behind your carry; she is fragile with no escape
- **Claim**: Paige should position behind her lane partner and her carry; a dead Paige saves nobody.
- **Reason**: low solo-kill threat, fragile up close, no escape tool.
- **Applies when**: always. **Does not apply when**: not stated.
- **Checkable facts**:
  - Low health: matches (650, 43rd of 45).
  - No mobility ability in her kit: matches [inferred] (none of her four abilities moves her).
  - [paige-dodge] adds her "base DPS is low, so don't miss last hits": differs (burst DPS 66.6, 7th of 45; sustained
    49.0, 2nd of 45).
- **Source**: [paige-dodge: playstyle tips] Dodge.gg Team, 2026-03-21, rank not stated, pre-patch (kit section wrong,
  see warning).

## Matchups

### Rat King: hardest opponent, best teammate
- **Claim**: Rat King is her worst matchup and her best ally. Against him buy Rebuttal for melee pressure and
  Healbane or Rusted Barrel against sustain.
- **Reason**: with him on her team, her barriers and ultimate heal pair with his crowd control and area denial.
  Win-rate figures are given (48.6% vs, 63.7% with).
- **Applies when**: Rat King in the match. **Does not apply when**: not stated.
- **Checkable facts**:
  - Win rates: not in our pages.
  - Rebuttal heals for parried damage and returns it (Vitality T1): matches.
  - Healbane -35% healing; Rusted Barrel -32% fire rate, -8% bullet resist: matches.
- **Source**: [paige-gamesgg: counters and synergy] Abdalla, 2026-10-12, pre-patch.

## Where sources disagree

- **What her abilities are.** [paige-dodge] describes a time-mage kit that is not in the game; [paige-gamesgg]
  matches the game files on every listed number.
- **Build direction.** [paige-dodge]: spirit damage items (Mystic Burst, Cold Front, Torment Pulse, Mystic Reverb,
  Escalating Exposure) plus Heroic Aura and Ethereal Shift. [paige-gamesgg]: cooldown reduction, charges, Guardian
  Ward -> Divine Barrier, Rescue Beam. No overlap beyond Extra Spirit, Healing Rite, Sprint Boots, Boundless Spirit and
  Escalating Exposure (situational in games.gg).
- **Is her gun weak?** [paige-dodge] says low base DPS; [paige-gamesgg] gives her a 35-damage gun and buys
  High-Velocity Rounds. The game files side with the gun being strong (see below).

## Disagrees with the game files

- [paige-dodge] ability names Temporal Rift, Chrono Shift, Time Warp, Stasis Lock: not Paige's abilities (game files:
  Bookwyrm, Plot Armor, Captivating Read, Rallying Charge). Its skill priority, tips and matchups depend on them.
- [paige-dodge] "low base DPS": burst DPS 66.6 (7th of 45), sustained 49.0 (2nd of 45).
- [paige-dodge] Heroic Aura at 1,600 / tier II: `out/items.md` has it at Weapon T3, 3,200. Its "bonus damage to
  allies" description: the item gives bullet resist (17%) passively and fire rate + move speed on activation.
- [paige-gamesgg] base bullet damage 35: our page 33.28. Base health 680: our page 650 (a base-health cut on
  2026-11-26 would explain it; not checked here).
- [paige-gamesgg] Sprint Boots and Trophy Collector as Weapon items; Knockdown as Vitality: `out/items.md` has
  Sprint Boots and Trophy Collector as Vitality, Knockdown as Spirit T3.

## Bare recommendations

- [paige-dodge] build: early Extra Spirit, Mystic Burst, Sprint Boots, Healing Rite; mid Cold Front, Torment Pulse,
  Reactive Barrier, Heroic Aura; late Boundless Spirit, Ethereal Shift, Mystic Reverb, Escalating Exposure (all in
  current game files; reasons tied to the wrong kit).
- [paige-dodge] "favorable vs Abrams, Mo & Krill, Billy; even vs Dynamo, Bebop, Doorman; unfavorable vs Haze, Wraith,
  Drifter" (reasons use the wrong kit).
- [paige-gamesgg] early: High-Velocity Rounds, Healing Rite, Extra Spirit; mid: Duration Extender, Arcane Surge or
  Stamina Mastery, Rescue Beam, Improved Spirit; late: Superior Duration, Boundless Spirit; situational: Escalating
  Exposure (all in current game files).
- [paige-gamesgg] Victor and Seven are "manageable" (about 51%).

## Gaps

- No source explains when to put Plot Armor on yourself vs the carry in a fight, or how her build changes against
  heavy anti-heal or dive.
- Captivating Read delay/radius, piercing bullets and Rallying Charge's refund condition are claimed but not in our pages.
