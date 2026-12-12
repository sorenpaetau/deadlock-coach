# Drifter: playbook (opinion layer)

What written guides say about playing Drifter, paraphrased, with the reasons they give. This is opinion, not fact: the
facts live in `ontology/heroes/drifter.md`, `out/items.md` and `ontology/mechanics/*.md`, and every number below is
checked against those pages. Read each entry as "a guide writer thinks this, for this reason, under these conditions";
weigh it, do not obey it. Sources: a data-driven build page from dodge.gg [drifter-dodge] (2026-03-21, pre-patch) and
a games.gg guide [drifter-gamesgg] (posted 2026-10-12, updated 2026-11-26, the patch day; it says it reflects the
2026-11-26 update, but some of its numbers predate build 6913). Neither author states a rank, and both sites mostly
publish build lists: treat these as weaker evidence than a top player's commentary.

Ability names used here: 1 = Rend, 2 = Stalker's Mark, 3 = Bloodscent (passive), 4 = Eternal Night (ultimate).
Note that the item **Stalker** (Weapon T2) and the ability **Stalker's Mark** are different things.

## Concepts

- **Isolated**: an enemy hero with no allies near them. Bloodscent's card has an "Isolation Range" of 20 m; the guides'
  whole plan is built on catching enemies alone.
- **Bloodscent stacks**: permanent weapon damage Drifter gains when an enemy dies near him (the guides say: an isolated
  enemy). They are a snowball: each kill makes the next one easier.
- **Snowball hero**: a hero whose early kills compound into a much stronger late game, and who falls off if denied them.
- **Max an ability**: put all three upgrade tiers (T1-T3) into it.
- **Roam / gank**: leave your lane to kill an enemy in another lane.
- **Teleport engage**: Stalker's Mark lets Drifter re-cast to appear behind a bleeding target.
- **Close range**: inside the distance where close-range items (Close Quarters, Point Blank) and Drifter's gun (full
  damage to 22 m) work best.
- **Sell order**: which early items to sell first when slots fill up with Tier 4 items.
- **Spirit comp / spirit characters**: an enemy team whose damage comes mostly from abilities.

## Kit and skill order

### Max Rend first
- **Claim**: Put ability points into Rend until it is maxed, then Stalker's Mark, then Bloodscent; take the ultimate
  whenever it is available.
- **Reason**: Rend is his main burst ability (cone of spirit damage, bonus melee damage up close), and the third
  upgrade adds a silence that stops a target escaping or casting. [drifter-gamesgg] adds that the order is the safe
  default and most important against spirit-heavy teams (four or more spirit heroes); on mixed teams it is flexible.
- **Applies when**: default. **Does not apply when**: [drifter-gamesgg] says a mixed or gun-heavy enemy team allows a
  different order (not specified).
- **Checkable facts**:
  - Rend is a cone of spirit damage with bonus melee damage at close range: matches (Damage 40 +1.4 x SP, cast range
    16 m, close range 8 m, `ontology/heroes/drifter.md`).
  - Rend T3 silence: [drifter-dodge] says 2.3 s: differs (our page 2 s, close range only); [drifter-gamesgg] says 2 s:
    matches.
  - Rend is the only ability with counted damage in his rotation: matches (rotation share 19% at mid; label "gun").
    So the argument for Rend first is its silence and burst, not that Drifter is a spirit hero [inferred].
- **Source**: [drifter-dodge] Dodge.gg Team, 2026-03-21, rank not stated, pre-patch; [drifter-gamesgg] Abdalla,
  2026-11-26, rank not stated.

### Stalker's Mark: mark, then teleport behind
- **Claim**: Max Stalker's Mark second; it is the engage. Land the mark, re-cast to appear behind the target, Rend at
  close range, then shoot.
- **Reason**: the mark bleeds the target and the re-cast puts Drifter at point-blank range behind them; upgrades cut
  its cooldown and raise the bleed, so more assassination windows.
- **Applies when**: hunting a lone target. **Does not apply when**: the target is grouped (see "Playing into groups").
- **Checkable facts**:
  - Bleed on first target hit, re-cast to appear behind them while they bleed: matches (2% current health per
    second, 5 s duration, 26 s cooldown).
  - Upgrades reduce cooldown and raise the bleed: matches (T2 -10 s and +3 s duration, T3 +1.5% bleed).
  - Not mentioned by either guide: T1 is -8% bullet resist and T3 also cuts the target's healing by 40% (our page).
- **Source**: [drifter-dodge] 2026-03-21, rank not stated, pre-patch; [drifter-gamesgg] 2026-11-26, rank not stated.

### Bloodscent: one early point, then max third
- **Claim**: Put one early point in Bloodscent for its detection; its scaling is less urgent than Rend and Stalker's
  Mark, so max it third.
- **Reason**: the passive finds isolated enemies (trail, heartbeat sound) and every isolated kill near Drifter adds
  permanent weapon damage, so it is how he snowballs.
- **Applies when**: default. **Does not apply when**: not stated.
- **Checkable facts**:
  - Amplified damage 15%: matches (card Amplified Damage 15%).
  - Trigger condition: the guides say "isolated" enemies; our page's tooltip text says enemies "low on health", while
    the card has an Isolation Range of 20 m and T1/T2 refer to isolated heroes: differs / unclear in our pages.
  - Permanent weapon damage on kills: matches that it exists (Permanent Weapon Damage 3%); that it is per isolated kill
    near him: not in our pages.
  - Blood trail: matches (text). Heard from far away / heartbeat: not in our pages.
  - T3 +12% amplified damage ([drifter-gamesgg], raised from 11% on 2026-10-30): matches (AmpDamagePercent 12).
- **Source**: [drifter-dodge] 2026-03-21, rank not stated, pre-patch; [drifter-gamesgg] 2026-11-26, rank not stated.

### Eternal Night makes a teamfight into isolated targets
- **Claim**: Use the ultimate before a fight to blind key enemies (the carry) and make them count as isolated, then
  mark and teleport onto them.
- **Reason**: it switches on all his isolation bonuses even when enemies are grouped.
- **Applies when**: teamfights. **Does not apply when**: not stated.
- **Checkable facts**:
  - Darkness limits their vision, they are revealed to Drifter and count as isolated: matches (text; reduced vision
    15 m, duration 6.5 s, cooldown 145 s).
  - Hits 2 enemies at base, T3 +2.75 s and +1 target: matches (Max Targets 2; T3 2.75 s, +1).
- **Source**: [drifter-dodge] 2026-03-21, rank not stated, pre-patch; [drifter-gamesgg] 2026-11-26, rank not stated.

## Play style

### Accept a weak lane and roam early
- **Claim**: Drifter's lane is the weakest part of his profile; do not try to win it by trading. Once you have the
  Stalker item and your 800-soul items, go kill people in other lanes; still sitting in lane at 8 minutes with no
  kills is a mistake.
- **Reason**: Bloodscent and Trophy Collector only pay off when enemies die near you, so farming passively works
  against the hero; the site's play-style scores rate his lane pushing 10 of 100.
- **Applies when**: early and mid game. **Does not apply when**: see the opposing plan from [drifter-dodge] in "Where
  sources disagree".
- **Checkable facts**:
  - Play-style scores (DPS 69, farming 51, brawling 31, lane pushing 10): not in our pages.
  - Weak lane: partly matches as numbers (burst DPS 47.4, 33rd of 45; but bullet damage 7th of 45 and health regen
    1st of 45).
  - Stalker (item) is 1,600 souls: matches (Weapon T2).
- **Source**: [drifter-gamesgg] Abdalla, 2026-11-26, rank not stated.

### Farm first, then take opportunistic kills
- **Claim**: In lane, last-hit and trade with Rend at melee range when safe, farm jungle camps if the enemy plays
  safe, and only look for the laner once Stalker's Mark is up and they overextend.
- **Reason**: Drifter needs items to come online; forcing losing fights sets him back.
- **Applies when**: laning. **Does not apply when**: not stated.
- **Checkable facts**: none checkable.
- **Source**: [drifter-dodge] Dodge.gg Team, 2026-03-21, rank not stated, pre-patch.

### Hunt isolated targets in mid game; avoid groups without the ultimate
- **Claim**: Mid game, use Bloodscent to find lone farmers and run the sequence: find, mark, teleport, Rend (silence
  at T3), shoot with Close Quarters active. Value comes from picks before objectives, not from grouping. Without the
  ultimate, do not fight into grouped enemies.
- **Reason**: his strengths (amplified damage, stacks) need isolation; grouped enemies negate them.
- **Applies when**: mid and late game. **Does not apply when**: Eternal Night is up (it forces isolation).
- **Checkable facts**:
  - Close Quarters adds weapon damage within 15 m: matches (Weapon Damage 20%, Close Range 15 m).
  - Rend T3 silence only at close range: matches (text "if close range").
- **Source**: [drifter-dodge] 2026-03-21, rank not stated, pre-patch.

### Late-game teamfight role: flank the carry
- **Claim**: Late, flank while the team engages the front, blind the key targets with Eternal Night, mark the carry,
  kill, then use Shadow Weave to get out.
- **Reason**: he is a single-target assassin, not an area-damage hero.
- **Applies when**: late teamfights. **Does not apply when**: not stated.
- **Checkable facts**: Shadow Weave makes you stealthed and gives ambush damage: matches (13 s stealth, 37 s cooldown,
  +50% ambush weapon damage).
- **Source**: [drifter-dodge] 2026-03-21, rank not stated, pre-patch.

## Items

### Melee Lifesteal as the first buy
- **Claim**: Melee Lifesteal is the first item in most games, around minute 2.
- **Reason**: his trades are melee range (Rend up close, melee hits), so a heal on melee hit makes early trades
  forgiving and helps clear jungle camps ([drifter-dodge] gives the same reason for buying it early).
- **Applies when**: early. **Does not apply when**: not stated.
- **Checkable facts**:
  - Heals on melee hit: matches (Heal on Melee Hit 100, cooldown 8 s, 1.5x longer for light melee; 30% vs
    non-heroes; Vitality T1, 800).
  - "Feeds Rend's heal on hit": whether Rend counts as a melee hit for this item: not in our pages (Rend T3 deals 55%
    heavy melee damage, `UseHeavyMelee 1`, so it may [inferred]).
- **Source**: [drifter-gamesgg] 2026-11-26, rank not stated; [drifter-dodge] 2026-03-21, rank not stated, pre-patch.

### Close-range damage items fit the teleport
- **Claim**: Close Quarters early (then Point Blank mid game) is a natural fit.
- **Reason**: the teleport puts him behind the target at close range, and his gun loses damage past 22 m anyway;
  Point Blank also slows, which fits a hero who must stop a target escaping.
- **Applies when**: always. **Does not apply when**: not stated.
- **Checkable facts**:
  - Close Quarters: +20% weapon damage within 15 m, +20% melee resist: matches. [drifter-dodge] lists it as a mid-game
    1,600-soul Tier II item: differs (our files: Weapon T1, 800 souls).
  - Point Blank: weapon damage and a slow at close range: matches (+50% weapon damage, 20% slow, 15 m; Weapon T3,
    3,200).
  - Drifter's gun falls off from 22 m to 27 m: matches (full damage to 22 m, x0.6 at 27 m).
- **Source**: [drifter-dodge] 2026-03-21, pre-patch; [drifter-gamesgg] 2026-11-26; both rank not stated.

### Trophy Collector if you plan to roam
- **Claim**: Grab Trophy Collector early when you plan to roam for kills.
- **Reason**: it rewards the same thing his passive rewards (kills and assists).
- **Applies when**: a roaming plan. **Does not apply when**: not stated.
- **Checkable facts**: stacks on kill or assist, giving sprint, ability range and souls per minute, and persists
  through death: matches (Vitality T2, 1,600, max 16 stacks).
- **Source**: [drifter-gamesgg] 2026-11-26, rank not stated.

### Hunter's Aura is strong in 1v1s
- **Claim**: Hunter's Aura is one of the best mid-game items for him, and better in duels than it looks.
- **Reason**: it lowers the enemy's fire rate (not only a buff to you), which wins 1v1s, and still helps in
  teamfights.
- **Applies when**: duels and fights. **Does not apply when**: [drifter-gamesgg] notes it no longer affects enemies
  out of line of sight or behind walls (since 2026-10-30).
- **Checkable facts**:
  - Lowers nearby enemies' bullet resist and fire rate, doubled with only one enemy hero nearby: matches (-10% bullet
    resist, 15% fire rate, 15 m; Weapon T3, 3,200).
  - Line-of-sight rule: not in our pages.
- **Source**: [drifter-gamesgg] 2026-11-26, rank not stated.

### Slowing Bullets and Toxic Bullets in mid game
- **Claim**: Slowing Bullets mid game, and Toxic Bullets against tanky targets.
- **Reason**: the slow stops a target escaping after the engage; Toxic Bullets' bleed and healing cut make tanks
  melt.
- **Applies when**: mid game; Toxic Bullets vs tanks or healers. **Does not apply when**: not stated.
- **Checkable facts**:
  - Slowing Bullets builds a move slow: matches (24% slow, -20% dash distance, 3.5 s; Weapon T2, 1,600).
  - Toxic Bullets builds a max-health bleed and cuts incoming healing: matches (1.9% max health per second, -40%
    healing, 4 s; Weapon T3, 3,200).
- **Source**: [drifter-dodge] 2026-03-21, rank not stated, pre-patch.

### Glass Cannon when ahead, not as a comeback
- **Claim**: Glass Cannon is the snowball pick: buy it first among Tier 4 items if you are ahead; do not use it to
  come back from behind.
- **Reason**: its fire rate stacks come from kills and a death costs a stack; it also lowers your max health.
- **Applies when**: ahead. **Does not apply when**: behind.
- **Checkable facts**:
  - Weapon damage 85% (raised from 80% on 2026-10-30, per [drifter-gamesgg]): matches (Weapon Damage 85%).
  - Fire rate per kill, lost on death: matches (+7% per kill, max 8 stacks, a death removes 1 stack).
  - Max health penalty: matches (-13%); neither guide mentions it.
- **Source**: [drifter-gamesgg] 2026-11-26, rank not stated; [drifter-dodge] 2026-03-21, rank not stated, pre-patch.

### Lifesteal for duels: Leech, Vampiric Burst
- **Claim**: Leech makes him very hard to kill in a 1v1 ([drifter-dodge]); Vampiric Burst's active can flip fights
  that look lost, even at low health ([drifter-gamesgg] calls it a "1v6 item").
- **Reason**: he fights long gun duels in close range, so lifesteal scales with his weapon damage.
- **Applies when**: duels, extended fights. **Does not apply when**: heavy enemy anti-heal (not stated by the guides;
  Leech partly answers it, see facts).
- **Checkable facts**:
  - Leech: 30% bullet and 30% spirit lifesteal, reduces enemy healing reduction: matches (Vitality T4, 6,400).
  - Vampiric Burst active: 75% bullet lifesteal, +34% fire rate, +75% ammo for 5 s, 30 s cooldown: matches (Vitality
    T4, 6,400).
- **Source**: [drifter-dodge] 2026-03-21, pre-patch; [drifter-gamesgg] 2026-11-26; both rank not stated.

### Superior Duration and Spirit Snatch for ability-leaning builds
- **Claim**: Superior Duration lengthens Eternal Night, the teleport window and Rend's silence; Spirit Snatch is worth
  it if you maxed Rend and want more damage from it.
- **Reason**: duration multiplies his key windows; Spirit Snatch adds spirit damage on melee hits.
- **Applies when**: Rend-maxed or ultimate-focused builds. **Does not apply when**: not stated.
- **Checkable facts**:
  - Superior Duration +28% ability duration: matches (Spirit T3, 3,200). Which of his durations it extends (silence,
    teleport window): not in our pages [inferred that the 5 s bleed window and 6.5 s ultimate scale].
  - Spirit Snatch: extra spirit damage on melee hits and steals spirit resist and spirit power: matches (50 +0.84 x
    SP, Spirit T3, 3,200). Whether Rend counts as a melee hit: not in our pages.
- **Source**: [drifter-gamesgg] 2026-11-26, rank not stated.

### Silencer against spirit teams; Ricochet only with bullet procs
- **Claim**: Silencer is the go-to late item against heavy spirit compositions. Ricochet is only worth buying if you
  already have Silencer or Inhibitor.
- **Reason**: Silencer: not spelled out (implied: it shuts down ability users). Ricochet: not given; our item text
  says ricochets apply bullet procs, which would spread Silencer and Inhibitor build-up [inferred].
- **Applies when**: spirit-heavy enemies. **Does not apply when**: not stated.
- **Checkable facts**:
  - Silencer: bullets build up a 2.5 s silence and reduce the target's spirit damage by 25%: matches (Weapon T4,
    6,400).
  - Ricochet applies bullet procs to 2 extra targets at 65% damage: matches (Weapon T4, 6,400).
  - Inhibitor builds up an outgoing damage cut and healing cut: matches (Vitality T4, 6,400).
- **Source**: [drifter-gamesgg] 2026-11-26, rank not stated.

### Crippling Headshot over raw damage against tanks
- **Claim**: Against tanks, Crippling Headshot beats another raw damage item.
- **Reason**: not given; the item lowers both resists and healing [inferred from the facts].
- **Applies when**: tanky enemies. **Does not apply when**: not stated.
- **Checkable facts**: -16% bullet resist, -16% spirit resist, -40% incoming healing for 12 s: matches (Weapon T4,
  6,400).
- **Source**: [drifter-gamesgg] 2026-11-26, rank not stated.

### Disarming Hex over Metal Skin
- **Claim**: Disarming Hex is stronger than Metal Skin in most situations, and also works against spirit heroes such
  as Infernus, Mirage, Celeste, Seven and Mina.
- **Reason**: not given beyond "handles the same threats and more".
- **Applies when**: defending against gun threats. **Does not apply when**: not stated.
- **Checkable facts**:
  - Disarming Hex disarms one target and lowers their bullet resist: matches (4.25 s, -13%, 16 s cooldown, Spirit T3,
    3,200).
  - Metal Skin makes you immune to bullets: matches (5 s, 24 s cooldown, Vitality T3, 3,200).
  - That a disarm works against spirit heroes' abilities: not in our pages; the item text says only "disarms", which
    stops weapon use, so against ability damage this is doubtful [inferred].
- **Source**: [drifter-gamesgg] 2026-11-26, rank not stated.

### Situational defensive items by enemy
- **Claim**: Counterspell against a long list of ultimates (Abrams, Lash, Wraith, Pocket, Infernus...); Dispel Magic
  against debuffs such as Infernus, Lady Geist, Seven's stun, Bebop's bomb, Warden's cage; Unstoppable against
  Dynamo's and Mo & Krill's ultimates, curses, disarms and mid-boss fights; Indomitable against many ultimates;
  Slowing Hex against mobile heroes; Unstoppable also "essential" against stun-heavy teams ([drifter-dodge]).
- **Reason**: each answers a specific threat type (parry an ability, cleanse a debuff, block CC, stop movement).
- **Applies when**: those enemies are present. **Does not apply when**: [drifter-gamesgg] warns against Slowing Hex
  into teams without mobile heroes.
- **Checkable facts**:
  - Counterspell: the next parry protects from enemy abilities and items: matches (Vitality T3, 3,200).
  - Dispel Magic purges non-ultimate debuffs and cannot be used while stunned: matches (Vitality T3, 3,200). So
    "Dispel vs Seven stun" only works after the stun ends, against a lingering effect [inferred]; "vs Warden cage":
    Binding Word is Warden's ability 3, so it is non-ultimate and purgeable by the text rule [inferred], but
    `ontology/mechanics/effects.md` and `ontology/heroes/warden.md` tag it "hero ability (ult)" (see "Disagrees with
    the game files").
  - Unstoppable blocks stun, silence, sleep, root, disarm: matches (Vitality T4, 6,400).
  - Indomitable: barrier on the next stun/immobilize/silence: matches (Vitality T4, 6,400).
  - Slowing Hex slows and silences movement items and abilities: matches (Spirit T2, 1,600).
- **Source**: [drifter-gamesgg] 2026-11-26, rank not stated; [drifter-dodge] 2026-03-21, rank not stated, pre-patch.

## Matchups

### Good into immobile or close-range targets
- **Claim**: Favourable: Mirage (no escape, deleted by the teleport burst), Shiv (outgunned at close range by a fed
  Drifter), Holliday (Rend's silence shuts her kit) per [drifter-dodge]; Shiv, Warden, Sinclair, Solomon and Pocket per
  [drifter-gamesgg], because they lack the mobility to escape or the tools to punish him before he gets the kill.
- **Reason**: as stated in each.
- **Applies when**: laning or roaming into them. **Does not apply when**: not stated.
- **Checkable facts**: none beyond the Rend silence (2 s, close range only: matches).
- **Source**: [drifter-dodge] 2026-03-21, pre-patch; [drifter-gamesgg] 2026-11-26; both rank not stated.

### Bad into range, crowd control and peel
- **Claim**: Unfavourable: Seven (area stun and sustained damage in teamfights), Haze (matches his burst, outscales in
  gunfights), Ivy (peel and heals deny the kill) per [drifter-dodge]; Paige, Graves, Seven, Baba, Rat King and Haze per
  [drifter-gamesgg], because they out-range him, have CC that stops the engage, or deal enough ranged damage that he
  cannot close the gap.
- **Reason**: he must reach close range; range and CC deny that.
- **Applies when**: those heroes are on the enemy team. **Does not apply when**: not stated.
- **Checkable facts**: Drifter needs close range: matches (gun falloff from 22 m; Rend close range 8 m).
- **Source**: [drifter-dodge] 2026-03-21, pre-patch; [drifter-gamesgg] 2026-11-26; both rank not stated.

## Playing against Drifter

### Stay grouped; buy anti-gun tools
- **Claim**: He struggles against grouped enemies and falls behind if shut down early; the best counter items are
  Metal Skin, Disarming Hex and Knockdown.
- **Reason**: grouping removes isolation (his damage amp and stack source); his damage is mostly gun, which Metal
  Skin and Disarming Hex blank. Knockdown: no reason given.
- **Applies when**: facing Drifter. **Does not apply when**: during Eternal Night, which counts its targets as
  isolated anyway.
- **Checkable facts**:
  - His damage is mostly gun: matches (gun is 81% of his mid damage profile; label "gun").
  - Knockdown stuns 0.5 s after a 2 s delay: matches (Spirit T3, 3,200).
- **Source**: [drifter-dodge] 2026-03-21, pre-patch; [drifter-gamesgg] 2026-11-26; both rank not stated.

## Where sources disagree

- **Lane plan.** [drifter-dodge]: farm efficiently, he needs items; take kills only when the laner overextends.
  [drifter-gamesgg]: the lane is weak, leave early, roaming is worth more than lane souls in the first 15 minutes.
- **Early items.** [drifter-dodge]: Headshot Booster, Melee Lifesteal, Sprint Boots, Healing Rite, then Close Quarters
  mid game. [drifter-gamesgg]: Melee Lifesteal, Close Quarters, Spirit Strike, Stalker (item), Sprint Boots, Trophy
  Collector. Only Melee Lifesteal and Sprint Boots overlap.
- **Late items.** [drifter-dodge]: Glass Cannon, Shadow Weave, Leech, Unstoppable. [drifter-gamesgg]: Glass Cannon,
  Lucky Shot, Silencer, Vampiric Burst, Frenzy, Crushing Fists, Spirit Burn. Only Glass Cannon overlaps.
- **Matchups.** Pocket: even [drifter-dodge] vs favourable [drifter-gamesgg]. Holliday: favourable [drifter-dodge],
  not listed in [drifter-gamesgg]. Both agree on Seven and Haze as bad and Shiv as good.
- **Rend first: why?** [drifter-dodge] for burst and the silence; [drifter-gamesgg] ties it to spirit-heavy enemy
  teams. Our pages label Drifter a gun hero (Rend is 19% of his mid damage).

## Disagrees with the game files

- Rend T3 silence: [drifter-dodge] 2.3 s; our page 2 s.
- Close Quarters: [drifter-dodge] lists it at 1,600 souls, Tier II; `out/items.md` has it at 800, Weapon T1.
- Shadow Weave: [drifter-dodge] lists it at 6,400, Tier IV; `out/items.md` has it at 3,200, Weapon T3.
- Base bullet damage: [drifter-gamesgg] 20.1; our page 20.90 (x3 pellets). [drifter-gamesgg] is dated the patch
  day, content may predate it. Its 6.80 bullets per second matches our 2.27 shots/s x 3 pellets [inferred].
- Bloodscent's trigger: both guides say isolated enemies; our tooltip text says "low on health" (card also lists a
  20 m isolation range). Unresolved in our pages.
- "Weapon damage among the highest in the game" ([drifter-dodge], late game with stacks): base burst DPS is 47.4,
  33rd of 45; only true with stacks and items, not checkable.
- Our own pages: `effects.md` and `heroes/warden.md` tag Binding Word as an ultimate, but it is Warden's ability 3.
  This changes the Dispel Magic answer for "Warden's cage". Flag for the ontology, not this page.

Other base stats in [drifter-gamesgg] that match `ontology/heroes/drifter.md`: health regen 3.5, clip 12, reload 2.44 s,
light/heavy melee 51.5/120, move speed 6.9, stamina 3, falloff 22-27 m, +0.515 bullet damage per boon. Not in our
pages: bullet speed 508 m/s, +1.58 light melee per boon, boon rewards ending at boon 32.

## Bare recommendations

- Builds: [drifter-dodge] Headshot Booster, Melee Lifesteal, Sprint Boots, Healing Rite -> Close Quarters, Bullet
  Lifesteal, Slowing Bullets, Toxic Bullets -> Glass Cannon, Shadow Weave, Leech, Unstoppable. [drifter-gamesgg]
  Melee Lifesteal, Close Quarters, Spirit Strike, Stalker (~7 min), Sprint Boots, Trophy Collector -> Fortitude,
  Hunter's Aura, Point Blank, Burst Fire, Swift Striker -> Glass Cannon, Lucky Shot, Silencer, Vampiric Burst, Frenzy,
  Crushing Fists, Spirit Burn.
- Stalker (the item) is a core early buy. [drifter-gamesgg]
- Fortitude is a core mid-game buy for healing and regen. [drifter-gamesgg]
- Sell order: Melee Lifesteal first, Stalker second, Trophy Collector fourth. [drifter-gamesgg]
- Swift Striker is cheap enough to sell later. [drifter-gamesgg]
- Synergies: Paige, Rat King, Baba, Seven, Graves; avoid Solomon and Shiv (same role). [drifter-gamesgg]
- Don't play passively after a death; don't buy Metal Skin when Disarming Hex is available. [drifter-gamesgg]

## Gaps

- Neither source is from a ranked top player or explains what to do when the enemy team stays grouped all game.
- Whether Rend counts as a melee hit for Melee Lifesteal / Spirit Snatch, and Bloodscent's exact trigger, are not
  settled in our pages.
