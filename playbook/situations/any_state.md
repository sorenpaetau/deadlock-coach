# Situations: Principles that hold in every state (how to think about buying and playing)

Opinion layer. Paraphrased from strong-player videos and Reddit (see `playbook/sources.md`, Run 4 tags `yt-<id>` / `rd-<postid>` and older tags). Counts are independent authors. Index: [situations.md](../situations.md).

These rows were tagged as true in every state. Where a principle really depends on a state (behind/ahead, enemy comp, clock, your hero type), the principle says which, so the index can cross-reference it. Fact checks cite `ontology/mechanics/*.md`, `out/items.md` and `out/heroes/*.md` (game build 6913).

## Buying philosophy
**How to recognise it**: every shop visit. No threshold; applies whenever you have souls to spend.

### Use a proven build as a menu, adapt it in the match, know why each item is there
- **Principle**: Start from a build by a player you trust (or a popular build, read its labels), keep the items that clearly raise your impact, and deviate for counters and for the lane in front of you. Know what every item in it does for your kit; do not copy the meta build item for item.
- **Reason**: Counter-buys answer what is actually threatening you, which is only known inside the match (AVG); counter-buying transfers across heroes while full builds do not (Reddit user); an identical meta build is predictable and easy to counter-build (MikeSwift); adapting to the enemy's strengths/weaknesses and your own kit is what wins the matchup (POSHYPOP: e.g. lean spirit vs thin hitboxes, gun vs big-hitbox high-HP lanes).
- **Checkable facts**: none numeric. (Our own data, not an author: in `build-adherence`, close followers bought ~36% of what their build lists, i.e. builds are used as menus.)
- **Who says it**: 6 authors (widely repeated): AVG [yt-wQCYfKbIkW4], MikeSwift [yt--k9wju_Q_pA], Reddit user [reddit-start-building c:oxlfeqp], POSHYPOP [yt-nkpDMW4bi9Y], Eskay [yt-mOyPbucB8NI], WhichWireDL [yt-7LJTu0xNcIw]; 4 post-patch.
- **Who disagrees**: on degree only: AVG says follow the build roughly left to right; POSHYPOP, WhichWireDL and MikeSwift argue against building a popular list left to right every game. Tangerine [yt-zjnLopdtpdg] says not to overthink items at all, map play matters more (no reason given).

### Fit items to what your hero can actually use
- **Principle**: Buy along your hero's scaling and kit: no raw spirit power on a hero whose abilities barely scale with it (take gun/HP plus utility spirit items), no proc item you cannot reliably trigger, build-up items only with high per-shot build-up or fire rate, and do not force an off-role build because it "counters" the lane. Heroes with built-in cooldown refunds get extra value from active items.
- **Reason**: An unproccable or unscaled stat gives nothing (Reddit user: Spirit Burn early; Piggy: Rat King); fire rate is the only way to apply build-up faster (Midknight); the counter only works if your hero can do it, so lean on the kit's real strengths (POSHYPOP, WhichWireDL: build around what makes the hero annoying and its soul needs, and a build needing 70,000+ souls never comes online); kit cooldown refunds also hit items (Eskay).
- **Checkable facts**: Rat King's barrier scales off max HP and ignores resists: matches (`out/heroes/rat-king.md`, Royal Pestments 15% max HP, "does not benefit from resists"). Violet's ability 1 cuts item cooldowns at half the ability rate: matches (`out/heroes/violet.md`). Violet's ability 1 has an 8 s cooldown: differs: source says 8 s, our page says 22 s with 2 charges and 7 s charge delay (`out/heroes/violet.md`). 12 item slots: matches (`ontology/mechanics/economy_and_slots.md`, 9 base + 3 flex). Build-up per shot varies by hero: not in our pages.
- **Who says it**: 6 authors (widely repeated): Piggy [yt-Wc1Se8e2gzU], Reddit user [rd-1y76i38 c:19tmtzruekfgk], Midknight [yt-3vrr5wzCAbQ], POSHYPOP [yt-nkpDMW4bi9Y], WhichWireDL [yt-7LJTu0xNcIw], Eskay [yt-mOyPbucB8NI]; 5 post-patch.
- **Who disagrees**: none found.

### Build small to big; buy the component first; do not bank for a T4
- **Principle**: Buy cheap items and components that upgrade into what you want later, rather than saving for one expensive item; do not sit on souls for a T4 in lane. Order purchases cheap to expensive. Rough clock from one source: Tier I decides lanes, Tier III is the mid-game spike, Tier IV usually after ~20 min.
- **Reason**: Per soul, T1-T2 items are the most stat-efficient; builds only go past T2 because slots run out (Midknight). The component's cost counts toward the upgrade, so you are strong along the way and its souls are not wasted (WhichWireDL, Deadlock Bible, Midknight). Note: the upgrade inherits the component's stats, it does not add them on top (WhichWireDL).
- **Checkable facts**: tier costs 800/1,600/3,200/6,400: matches (`ontology/mechanics/economy_and_slots.md`). An upgrade consumes the component and you pay the difference: matches, tagged [inferred] (`ontology/mechanics/economy_and_slots.md`). Upgrade inherits rather than adds the component's stat (Opening Rounds' velocity): not in our pages. "T1 is best value per soul": not in our pages. "T4 after ~20 min": not in our pages (our own eternus-25 data: median first T4 ~22.4 min).
- **Who says it**: 3 authors (some): Midknight [itemize-video], WhichWireDL [yt-7LJTu0xNcIw], Deadlock Bible editorial team [bible-souls]; 2 post-patch.
- **Who disagrees**: partly Dreamer [yt-QpUUlNRkZMM]: later in the game, rush impactful T4 actives rather than small damage-amp items (see "Own active items and practise them").

### Reach 4,800 souls spent in each category you rely on
- **Principle**: Treat the first 4,800 souls spent in a category (weapon, vitality, spirit) as a power spike. Plan the build to reach it in every category you depend on (a gun build still puts just enough into spirit), do not park at 3,200, and count the distance: the item that completes 4,800 buys its own stats plus the spike.
- **Reason**: The 3,200 to 4,800 step is the largest single investment-bonus jump in every category, so that 1,600-soul step is one of the best deals in the shop; later steps still help but far less per soul (Hitscan: about 57 souls per weapon-damage point on that step vs 200-457 afterwards).
- **Checkable facts**: Weapon 18 → 46, Vitality 20 → 38, Spirit 19 → 38 at 4,800: matches (`ontology/mechanics/economy_and_slots.md`). Weapon 800 → 9%, max 115% at 28,800: matches (same file). ~57 souls per point on the 3,200-4,800 step: matches (1,600 / 28, `ontology/mechanics/formulas.md` §5 table). Base 50 weapon damage becomes 72 at +46%: matches within rounding (50 × 1.46 = 73, additive model, `ontology/mechanics/formulas.md` §1.2). Haze buys spirit early because her ammo scales with spirit power: matches (`ontology/mechanics/formulas.md` §6 lists Haze clip under SpiritScaling). Surge of Power is a T3: matches (`out/items.md`). 9 base slots + 3 from enemy Walkers: matches (`ontology/mechanics/economy_and_slots.md`). Half refund after leaving the shop: matches (sell ratio 0.5, same file). Full refund on undo before leaving the shop: not in our pages. "Valve said maxing one tree is not optimal": not in our pages.
- **Who says it**: 3 authors (some): Midknight [itemize-video] (WhichWireDL [yt-7LJTu0xNcIw] repeats it with his own example, counted under Midknight), Hitscan [yt-UDgvtNz5TdU], Deadlock Bible editorial team [bible-souls]; 2 post-patch.
- **Who disagrees**: none found.

### A multiplier item is worth what it multiplies (cooldown, duration)
- **Principle**: Buy flat stats first and add multipliers (cooldown reduction, duration) once there is a lot to multiply: several active or cooldown items, or one maxed key ability you want up all the time. Superior Duration also lengthens active items; Transcendent Cooldown's extra over Superior Cooldown is mostly item cooldown reduction, so it needs about four actives (or three plus cooldown passives).
- **Reason**: A % multiplier only multiplies what you already have (Midknight). With duration and cooldown both, a maxed self-buff covers its own cooldown (Prez); Transcendent costs +3,200 souls for 5% more ability CDR, so the value is the item CDR (Rgpenguin, SpookiShow); Superior Duration extends Vampiric Burst / Unstoppable too (Tinjus).
- **Checkable facts**: Superior Cooldown 20%, Transcendent 25% ability and 25% item CDR: matches (`out/items.md`). +3,200 souls for the upgrade: matches (T3 3,200 → T4 6,400, `ontology/mechanics/economy_and_slots.md`). Superior Duration affects items: matches (`out/items.md`, "abilities and items"). "20% CDR ≈ 20% more casts": not in our pages (arithmetic gives 1/0.8 = 25% more casts; `ontology/mechanics/damage_and_stacking.md` says CDR stacks diminishingly). Rat King barrier 15% base and 15% bullet-return chance: matches (`out/heroes/rat-king.md`).
- **Who says it**: 5 authors (widely repeated): Midknight [yt-3vrr5wzCAbQ], SpookiShow [yt-Mb5HddaRRxU], Rgpenguin [yt-Cw9C_NjaWPE], Tinjus [yt-zHpRmHf_3Jo], Prez [yt-TS8dnbUZlV8]; 4 post-patch.
- **Who disagrees**: on timing: SpookiShow says consider Transcendent earlier when the build has many cooldown items; Rgpenguin calls it overrated and buys it last.

### Tempo items win now and fall off; farm items buy time (depends on your hero type)
- **Principle**: State: your hero type and the next fight. Tempo/snowball heroes buy items that win fights now (Stalker, Headshot Booster, early Spirit Shielding, a component like Extended Magazine) and use them; scaling farmers buy farm-speed items early (Cultist Sacrifice, Tesla Bullets, Ricochet) then general items. Anyone can make a tempo buy just before a rift. A cheap early DPS active like Fury Trance is a tempo item to sell later.
- **Reason**: Tempo items are strong at once but fall off; farm items get a scaling hero to its items sooner; rift fights swing games (Midknight). Fury Trance is cost-effective early damage for right-click heroes, sold to free the slot (Reddit user).
- **Checkable facts**: Cultist Sacrifice gives extra NPC damage and extra souls on sacrifice: matches (`out/items.md`, 170% bonus souls, +30% weapon damage vs NPCs).
- **Who says it**: 2 authors (some): Midknight [yt-3vrr5wzCAbQ], Reddit user [rd-1yhc3om c:19txk4q611jkx]; 2 post-patch.
- **Who disagrees**: none found.

### Own active items and practise them
- **Principle**: Budget at least one active item and keep actives in the build even if you forget to press them. Early, a cheap active with real base damage (Cold Front) beats small raw spirit items; later, an impactful T4 active beats a small damage amp.
- **Reason**: Actives are strong and some change how a hero plays (Vyper with Split Shot), so using them is a core skill (Midknight). Small early spirit stats barely move ability damage, while one Cold Front cast out-damages several ability ticks and adds spirit resist (Dreamer).
- **Checkable facts**: Cold Front has base damage and spirit resist: matches (`out/items.md`, 95 + 0.465×SP, 6% spirit resist). Kudzu tick 10 → 14 with Extra Spirit: not in our pages.
- **Who says it**: 3 authors (some): Midknight [itemize-video], Deadlock Bible editorial team [bible-souls] (bare "budget one active"), Dreamer [yt-QpUUlNRkZMM]; 1 post-patch.
- **Who disagrees**: none found.

### Do not overvalue what the post-game graph can measure
- **Principle**: Utility items (Silence Wave, small shred) often give more than a damage item whose output shows in the damage graph; Torment Pulse is fine on real tanks but over-bought on mildly tanky heroes.
- **Reason**: Post-game damage graphs reward damage items with instant feedback; the value of CC and shred is real but hidden.
- **Checkable facts**: none.
- **Who says it**: 1 author (single source): Midknight [yt--KOAn9KF2ls]; 1 post-patch.
- **Who disagrees**: none found.

### Prefer the item that hits more enemies over the one that adds damage
- **Principle**: Between a raw damage item and an area/radius item (Mystic Expansion → Greater Expansion), take the radius; when slots are full, sell a weaker utility item rather than the radius item.
- **Reason**: Hitting more people is worth more than more damage on fewer; a bigger radius also stacks per-hit effects faster.
- **Checkable facts**: Greater Expansion upgrades from Mystic Expansion: matches (`ontology/mechanics/economy_and_slots.md`).
- **Who says it**: 1 author (single source): pot_dl [yt-J_4lqe2WleQ]; 1 post-patch.
- **Who disagrees**: none found.

### Do not pick items by raw win rate
- **Principle**: Compare an item only against items of the same price and read its win rate as "wins with its buyers", not proof it wins. By that method he skips Ricochet, Capacitor and Express Shot unless the hero gives a reason, and rates Active Reload the best value of the strong weapon items.
- **Reason**: Expensive items show high win rates because players already winning can afford them (Frenzy bought around 32 min on average), so raw win-rate lists are mostly price lists; stats show association, not cause.
- **Checkable facts**: Active Reload 1,600, +25% fire rate for 7 s: matches (`out/items.md`). Lucky Shot one bullet in four for double damage: matches (`out/items.md`, 25% proc, +100%). Berserker up to +70%: matches (`out/items.md`, 7% × 10 stacks). Fleetfoot 1,600, +6% weapon damage: matches (`out/items.md`). Glass Cannon costs 13% health: matches (`out/items.md`). Win-rate figures by price: not in our pages (behaviour layer).
- **Who says it**: 1 author (single source): Hitscan [yt-UDgvtNz5TdU]; 1 post-patch.
- **Who disagrees**: Deadlock Bible editorial team [bible-souls]: read pick rate and win rate together; high pick + high win is core, high win + low pick is a situational counter worth learning (the page itself warns low-pick high-win can be selection bias).

### Choose ability points by whether the lane can kill you (lane state)
- **Principle**: State: early lane, behind or even. Take the survivability point (e.g. Abrams' passive for +200 max HP) if you are in kill range without it; otherwise rush the damage point.
- **Reason**: Neither order is right in general; it depends on whether the enemy lane can kill you.
- **Checkable facts**: Abrams passive first point gives 200 max health: matches (`out/heroes/abrams.md`, T1 Max Health 200).
- **Who says it**: 1 author (single source): POSHYPOP [yt-nkpDMW4bi9Y]; 1 post-patch.
- **Who disagrees**: none found.

### Late damage item by the fights you take (late game)
- **Principle**: State: late game. Ballistic Enchantment if you mostly take team fights, Berserker if you mostly take side-lane fights.
- **Reason**: Ballistic grows per hero hit by the imbued ability; Berserker reaches its cap regardless of count.
- **Checkable facts**: Berserker max ~70%: matches (`out/items.md`, 7% × 10). Ballistic ~60% with three heroes, ~80% with four: matches (`out/items.md`, 20% per stack).
- **Who says it**: 1 author (single source): Piggy [yt-Wc1Se8e2gzU]; 0 post-patch.
- **Who disagrees**: none found.

### Imbue Surge of Power on your most reliable ability
- **Principle**: Put Surge of Power on a reliable ability whose cooldown is close to Surge's, not on a skillshot.
- **Reason**: A missed skillshot loses the imbue's spirit power and speed; a matching cooldown keeps the buff up.
- **Checkable facts**: Surge of Power cooldown 14 s: matches (`out/items.md`).
- **Who says it**: 1 author (single source): Sensu [yt-zxJyhMbDtmE]; 1 post-patch.
- **Who disagrees**: none found.

### A hybrid build kills without waiting on cooldowns
- **Principle**: A gun + spirit hybrid lets you take kills without relying on ability cooldowns.
- **Reason**: Not depending on cooldowns for kills matters (no further reason given).
- **Checkable facts**: none for the advice. (Aside: respawn is longer when your souls are above average: matches, `ontology/mechanics/macro.md`, +6 → +22 s when 0-20% richer than the enemy average, from 10:00.)
- **Who says it**: 1 author (single source): Adam [yt--15uvr9T5f0]; 1 post-patch.
- **Who disagrees**: none found.

### In low-rank lobbies, build to act on your own (low rank)
- **Principle**: State: low or middle rank. As a support, pick a build that lets you deal damage and act alone (e.g. an early spirit item plus a damage item on Rem) rather than a purely team-dependent one.
- **Reason**: At lower ranks teammates can feed away a won game, so the result depends more on you.
- **Checkable facts**: none.
- **Who says it**: 1 author (single source): Deadlock Aura 2bStron9er [yt-7zxDcfTBLOI]; 0 post-patch.
- **Who disagrees**: none found.

## Items named as good in almost any game
**How to recognise it**: any shop visit; these are claims that an item is a broad, low-regret buy. They are still opinion, and each is weighed against the counter-buying limits below.

### Dispel Magic is a default defensive buy
- **Principle**: Dispel Magic can be bought almost any game; it also clears enemy item debuffs and area effects listed as debuffs even while you stand in them. It is a broader answer than a narrow counter (e.g. a soft answer to Haze).
- **Reason**: Every hero has something in its kit or items that it removes, since it purges every non-ultimate negative effect; its 10% spirit resist keeps it useful when there is little to cleanse (HERESY); it heals and gives speed, enough to escape (Reddit user).
- **Checkable facts**: purges all non-ultimate negative effects, 10% spirit resist, 52 s cooldown, heal + move speed: matches (`out/items.md`; `ontology/mechanics/removal_and_immunity.md`). Removes all item debuffs: not in our pages. Scourge's aura counts as a removable debuff: not in our pages.
- **Who says it**: 3 authors (some): AShires [ashires-counters], HERESY [optional-items], Reddit user [rd-1y9vh6e c:19tgn0fr3jpyc]; 1 post-patch.
- **Who disagrees**: none found (HERESY expected a rework).

### Fury Trance: pop it after your abilities are spent
- **Principle**: Use self-limiting actives like Fury Trance only after spending all abilities; you can still chase by sliding with the bonus speed.
- **Reason**: Its silence does not matter while abilities are on cooldown, and its stamina lock does not matter if stamina is already spent.
- **Checkable facts**: Fury Trance silences you and locks stamina: not in our pages (`out/items.md` lists fire rate, move speed, spirit resist, 6.5 s, 18 s cooldown, no downside text).
- **Who says it**: 3 authors (some): Reddit user, Reddit user, Reddit user [rd-1yhc3om]; 3 post-patch.
- **Who disagrees**: the thread's OP called the item useless (not in our rows as a reasoned claim).

### Rebuttal is valuable through most of a match if you parry
- **Principle**: Rebuttal is a strong buy for anyone who parries often, best in lane (many melees thrown) and against heroes whose attacks guarantee parries (Viscous' puddle punch; Yamato combos with a stun).
- **Reason**: A parry already raises damage on the target, and Rebuttal adds a % damage boost to everything after it; % amps multiply all damage rather than adding to base (Midknight).
- **Checkable facts**: +30% damage after a parry: matches (`out/items.md`). ~18-20% melee resist + 75 HP: matches (`out/items.md`, 18% / 75).
- **Who says it**: 2 authors (some): Midknight [yt--KOAn9KF2ls], Reddit user [rd-1y674tb c:19t898insvwhw]; 2 post-patch.
- **Who disagrees**: none found.

### Battle Vest and Enchanter's Emblem are worth it on nearly every hero
- **Principle**: These two T2 Vitality items are good buys on nearly every hero; Battle Vest is called arguably the best item in the game.
- **Reason**: Overstatted for their cost and useful to everyone.
- **Checkable facts**: none.
- **Who says it**: 2 authors (some): Reddit user (both items), Reddit user (Battle Vest) [rd-1y674tb]; 2 post-patch.
- **Who disagrees**: none found.

### Fortitude's whole value is not having to base
- **Principle**: If you own Fortitude, almost never walk back to heal; it keeps you active on the map.
- **Reason**: Its regen after not taking damage replaces base trips; it gives HP and out-of-combat healing.
- **Checkable facts**: Fortitude gives only HP and healing: differs: source says HP + healing only, our page also lists +1.5 m/s move speed (`out/items.md`: 375 HP, 2.25% max-HP regen after 10 s, move speed 1.5m).
- **Who says it**: 2 authors (some): pot_dl [yt-_vn3iy98W3Q], Reddit user [rd-1y674tb c:19t89djddfsci]; 1 post-patch.
- **Who disagrees**: none found.

### Juggernaut is a buy on almost any hero
- **Principle**: Juggernaut (via Enduring Speed) fits almost any hero.
- **Reason**: It bundles slow resist, melee resist, regen, move speed and a fire-rate cut on enemies who shoot you, so it soft-counters much of the game, and as a T4 it adds health.
- **Checkable facts**: slow resist, melee resist, regen, move speed, fire-rate effect: matches (`out/items.md`). Adds health: differs: source says it adds health as a T4, our page lists Health Regen 15 and no bonus health (`out/items.md`).
- **Who says it**: 1 author (single source): Reddit user [rd-1y674tb OP]; 1 post-patch.
- **Who disagrees**: Reddit user [rd-1y674tb]: often stops at Enduring Speed rather than going to Juggernaut.

### Fleetfoot is a high-value T2 on most heroes
- **Principle**: Fleetfoot is worth buying on most heroes; Enduring Speed is the easy source of permanent extra move speed.
- **Reason**: No move-speed penalty while shooting, slide distance, weapon damage, bullet resist and a short-cooldown speed burst with slow resist.
- **Checkable facts**: slide distance, weapon damage, bullet resist, speed + slow resist active on 16 s: matches (`out/items.md`). No move penalty while shooting: not in our pages.
- **Who says it**: 1 author (single source): Reddit user [rd-1y674tb c:19t8jbwdkvn0i]; 1 post-patch.
- **Who disagrees**: none found.

### Warp Stone is good on nearly any hero
- **Principle**: Warp Stone suits nearly any hero.
- **Reason**: An escape, or a way to reach a target for an ultimate (Doorman example).
- **Checkable facts**: Warp Stone is a forward teleport (an escape or gap-closer): matches (`out/items.md`).
- **Who says it**: 1 author (single source): Chuckjoe/Joechuck [yt-cfkVK0JAH_0]; 0 post-patch.
- **Who disagrees**: none found.

### Cursed Relic and Unstoppable are valid counters against any hero
- **Principle**: Alongside hero-specific picks, Cursed Relic and Unstoppable always work as counters.
- **Reason**: Cursed Relic disables the target outright; Unstoppable makes you immune to crowd control.
- **Checkable facts**: Cursed Relic interrupts, silences, disarms, blocks items: matches (`out/items.md`). Unstoppable immune to stun, silence, sleep, root, disarm: matches (`ontology/mechanics/removal_and_immunity.md`; note it does not block anti-heal).
- **Who says it**: 1 author (single source): Xhitoman [yt--lEyasEsFZg]; 1 post-patch.
- **Who disagrees**: none found.

### Counterspell answers targeted abilities, if you will use it
- **Principle**: Counterspell is the strongest general answer to targeted abilities and has a use in almost every matchup, but skip it until you can remember to parry with it.
- **Reason**: A timed parry negates any ability aimed at you (hooks, Rem's ult, Lash's kit), but it is skill-gated and many players forget they own it.
- **Checkable facts**: next parry blocks enemy abilities and items: matches (`out/items.md`; `ontology/mechanics/removal_and_immunity.md`, which notes which abilities count is not stated).
- **Who says it**: 1 author (single source): Paz [yt-X5KmzW3tbYI]; 1 post-patch.
- **Who disagrees**: none found.

### Knockdown is for heroes who follow up themselves
- **Principle**: Do not treat Knockdown as a general team item; it is best on heroes that can kill the knocked target at once themselves.
- **Reason**: The stun is short, so its value depends on instant follow-up.
- **Checkable facts**: short stun after a delay: matches (`out/items.md`, 0.5 s stun after 2 s).
- **Who says it**: 1 author (single source): Reddit user [rd-1y9vh6e c:19tgn7xftn6e8]; 1 post-patch.
- **Who disagrees**: the parent comment framed Knockdown as a team-wide counter.

### Stamina Mastery if you tend to overpush
- **Principle**: If you overextend often, buy Stamina Mastery as an escape tool.
- **Reason**: Extra stamina lets you dash out when caught.
- **Checkable facts**: +2 stamina: matches (`out/items.md`).
- **Who says it**: 1 author (single source): Reddit user [rd-1y674tb c:19t89bfl8l2yt]; 1 post-patch.
- **Who disagrees**: Reddit user [rd-1y674tb c:19t8a0vwvwnk3]: Magic Carpet instead.

## Counter-buying in general
**How to recognise it**: you are deciding whether to buy an answer to a specific enemy. On the scoreboard: count how many enemies share the threat (damage type, mobility, healing, CC) and whether the threat is fed.

### Prefer counters that hit several enemies; one-hero counters only if cheap
- **Principle**: Buy the catch-all that answers a weakness several enemies share (Slowing Hex vs 3-4 movement heroes, Spirit Resilience vs a spirit team, Inhibitor when one healer keeps five alive). Counter a single enemy only when the item is cheap; for defensive anti-CC, count only reliable, impactful CC.
- **Reason**: An item's value scales with how many enemies share the archetype it answers, so a catch-all is used every fight; a single-hero counter only matters when that hero shows up. "You can't do damage if you're dead" (AShires): buy several defensive items if needed.
- **Checkable facts**: Inhibitor -40% healing: matches (`out/items.md`). Divine Barrier removes all non-stun debuffs: matches (`out/items.md`). Spirit Sap -30 spirit power, -9% spirit resist: matches (`out/items.md`).
- **Who says it**: 5 authors (widely repeated): DuckFilms [yt-f4s_56MZ2H8], Midknight [itemize-video], GuyWitaMustache [counter-guywita], AShires [ashires-counters], Reddit user [rd-1y9vh6e c:19tgn0fr3jpyc]; 1 post-patch.
- **Who disagrees**: DuckFilms argues against hard-countering one specific hero; the opposite view (one cheap counter can turn a fight) sits in other groups.

### Keep counter-buying small: it is a trade, and play is often the real answer
- **Principle**: Spend about 0-2 items on counters (Midknight: about two, never more than three, supports excepted). Before buying, check your own spikes, whether the enemy actually has answers to you, and whether playing more defensively, levelling an ability earlier, or staying near a teammate who owns the counter does the job. Many heroes (Baba, Solomon) are countered by draft and play, not items.
- **Reason**: A counter makes you stronger against one enemy and weaker against every other (Reddit user); too much counter-buying delays your own spikes (Reddit user, Reddit user); most problems are macro. Timing matters: Metal Skin at 15 min vs a strongly ahead Haze while you need ten minutes of split-push farm pays for itself, at 30 min after your spike it may not (Reddit user).
- **Checkable facts**: none numeric.
- **Who says it**: 5 authors (widely repeated): Reddit user [rd-1y9vh6e c:19tgc9dx5rtwg], Reddit user [rd-1y9vh6e], Midknight [itemize-video], Reddit user [reddit-macro-not-counters], Paz [yt-X5KmzW3tbYI]; 4 post-patch.
- **Who disagrees**: counter-video author [counter-video] sets a floor rather than a cap: everyone carries at least one situational survival item on top of the regular build (compatible: floor 1, ceiling 3).

### Match defence to the damage actually coming at you, decided in the match
- **Principle**: Read which way each enemy is building (ability points, first items) and buy the matching defence: spirit defence vs spirit, bullet defence vs gun. Skip bullet resist against heroes whose gun scales poorly (Infernus); buy Metal Skin vs Haze only if she maxes Fixation.
- **Reason**: Defensive souls only pay off against the damage type that is actually hitting you; a mismatched resist is wasted ("a loss of 3200"). What threatens you is only known inside the match (AVG).
- **Checkable facts**: Metal Skin costs 3,200: matches (`out/items.md`, Vitality T3).
- **Who says it**: 2 authors (some): DuckFilms [yt-f4s_56MZ2H8], AVG [yt-wQCYfKbIkW4]; 0 post-patch.
- **Who disagrees**: none found.

### Sort counters into hard and soft denial
- **Principle**: Hard denial stops a threat completely (cleanse, immunity); soft denial weakens it (resist, fire rate cut). Soft is usually the offensive pick, hard the defensive one (exceptions: Unstoppable, Indomitable, Divine Barrier, Dispel).
- **Reason**: Soft denial lets you trade harder through a threat; hard denial removes it for a window.
- **Checkable facts**: Rusted Barrel -32% fire rate: matches (`out/items.md`). Suppressor -28% fire rate on spirit damage: matches (`out/items.md`).
- **Who says it**: 1 author (single source): GuyWitaMustache [counter-guywita]; 0 post-patch.
- **Who disagrees**: none found.

### If nobody has bought your counter, play greedy (enemy has no counter item)
- **Principle**: State: the enemy has not bought the item that answers your hero. Build greedily and bully side laners; once a counter threat shows (a Vindicta, a Slowing Hex), stop pushing deep for waves that will come to your Walker anyway.
- **Reason**: Without the counter your strength is unanswered, and repeated bullying teaches the laner not to walk up alone; with the threat present an unneeded push is just risk.
- **Checkable facts**: none.
- **Who says it**: 1 author (single source): Nik Krajnc (coach) [yt-u_Sieyq31sQ]; 1 post-patch.
- **Who disagrees**: none found.

## How stats stack
**How to recognise it**: you already own (or the enemy already has) some of the stat you are about to add. Stacking rules are mechanics; the sources' rules below are checked against our pages, several of which mark the formula as untested.

### Resists and shred stack with diminishing returns; additive stats do not
- **Principle**: Expect less than the sum when stacking resist items, and enemy shred items also combine to less than their sum. Fire rate, weapon damage, spirit power and health keep adding linearly.
- **Reason**: Resists, shred, % damage penalties and amps multiply the damage that is left rather than adding percentages (ten 10% items give 65.1%, not 100%). Effective health still rises steeply with resist (90% resist is like 10× health).
- **Checkable facts**: resists multiply (1 − 0.9^10 = 65.1%; 40% + 20% = 52%): matches the assumed model, untested (`ontology/mechanics/formulas.md` §3.2, test S2). Shreds 25% + 20% combine to 40%: not in our pages (shred model unknown, `ontology/mechanics/formulas.md` §3.3). 52% resist minus 40% shred leaves 12%: not in our pages (one of the untested options, §3.3). Fire rate and weapon damage additive: matches the assumed model, untested (`ontology/mechanics/formulas.md` §1.2, §1.4). Spirit power additive: matches (`ontology/mechanics/formulas.md` §2.1). Damage amps and penalties diminish: matches (`ontology/mechanics/damage_and_stacking.md`, 2026-11-26). 90% resist ≈ 10× health: matches (EHP = HP / (1 − resist), `ontology/mechanics/formulas.md` §3.4).
- **Who says it**: 2 authors (some): Midknight [yt-3vrr5wzCAbQ], WhichWireDL [yt-7LJTu0xNcIw]; 2 post-patch.
- **Who disagrees**: none found (WhichWireDL argues against adding resist percentages linearly).

### Value % damage amps and % damage suppression highly
- **Principle**: % damage amplification (Rebuttal's parry amp) and % damage suppression (Inhibitor, Silencer) gain value as both sides buy more items.
- **Reason**: They multiply total damage instead of adding to base; four +20% weapon items give 180%, and a 30% amp on top gives 234%, not 210%. One item cutting an enemy's damage ~30% is like deleting 30% of their souls.
- **Checkable facts**: Inhibitor -30% damage: matches (`out/items.md`). Silencer -25% outgoing spirit damage: matches (`out/items.md`). Amp multiplies on top of weapon damage % (234% example): not in our pages (`ontology/mechanics/damage_and_stacking.md` only says amps diminish with each other).
- **Who says it**: 1 author (single source): Midknight [yt--KOAn9KF2ls]; 1 post-patch.
- **Who disagrees**: none found.

### Flat bonus damage on a self-healing ability is healed back
- **Principle**: State: your hero has a damaging ability that heals for a share of its damage. Prioritise flat proc items (Mystic Burst, Quicksilver Reload) early and land on-hit procs like Tankbuster with that ability.
- **Reason**: The added flat damage is also healed, roughly doubling both damage and healing; Tankbuster procs on every hero an area ability hits, so a multi-hit heals a lot.
- **Checkable facts**: Flog heals ~40% of its damage: matches (`out/heroes/lash.md`, heal vs heroes 40%). Mystic Expansion costs 800: matches (`out/items.md`, Spirit T1). Tankbuster procs once per hero hit: not in our pages. 1,300 healing from one Flog on four targets (sandbox): not in our pages.
- **Who says it**: 2 authors (some): Deathy [yt-6QUckxgfuzw], Midknight [yt-3vrr5wzCAbQ]; 2 post-patch.
- **Who disagrees**: none found.

### Team-wide shred vs a self-only amp
- **Principle**: Know whether a debuff item helps the team or only you: Bullet Resist Shredder and Mystic Vulnerability lower the target's resist for everyone; Escalating Exposure amplifies only your own damage.
- **Reason**: Team-wide shred multiplies all team damage on the target; a self-only amp does not.
- **Checkable facts**: Escalating Exposure amps "your Spirit Damage to the target": matches (`out/items.md`). Shredder and Mystic Vulnerability reduce the target's resist: matches (`out/items.md`).
- **Who says it**: 1 author (single source): WhichWireDL [yt-7LJTu0xNcIw]; 1 post-patch.
- **Who disagrees**: none found.

### Pair healing items with resistances
- **Principle**: When stacking healing, add resists too.
- **Reason**: The more resist you have, the more each healed HP is worth, since every HP takes more raw damage to remove.
- **Checkable facts**: consistent with the effective-health definition HP / (1 − resist): matches (`ontology/mechanics/formulas.md` §3.4).
- **Who says it**: 1 author (single source): SpookiShow [yt-Mb5HddaRRxU]; 1 post-patch.
- **Who disagrees**: none found.

### Chained crowd control gets shorter
- **Principle**: Follow-up CC on a target that was just CC'd is shortened; if your kill setup needs a second CC to land in full, buy Duration Extender or Superior Duration.
- **Reason**: A target hit by several CCs gains rising debuff resist, so chained CC lasts less and the target can parry or escape sooner.
- **Checkable facts**: chained CC grants scaling resist: matches (`ontology/mechanics/damage_and_stacking.md`, -15% per CC within 9 s, max -35%).
- **Who says it**: 1 author (single source): Dreamer [yt-QpUUlNRkZMM]; 0 post-patch.
- **Who disagrees**: none found.

### Fire-rate slows overlap poorly
- **Principle**: Do not count on stacking fire-rate slows; an extra fire-rate debuff item (Juggernaut) is worth less if your kit already provides one.
- **Reason**: Fire-rate reduction on a target is capped (source: 50%), so overlapping sources are partly wasted.
- **Checkable facts**: fire-rate slows stack with diminishing returns: matches (`ontology/mechanics/damage_and_stacking.md`, 2024-09-26). A hard 50% cap: not in our pages.
- **Who says it**: 1 author (single source): fatc_dl [yt-vN2POqkv0fk]; 0 post-patch.
- **Who disagrees**: none found.

### Do not double up on the same aura
- **Principle**: If a teammate has (or will core) Hunter's Aura or Heroic Aura, do not buy a second copy.
- **Reason**: These auras do not stack.
- **Checkable facts**: same aura does not stack: not in our pages.
- **Who says it**: 1 author (single source): Midknight [yt-3vrr5wzCAbQ]; 1 post-patch.
- **Who disagrees**: none found.

### Spirit power and boon-scaling stats stay useful late
- **Principle**: Raw spirit power is not "flat damage" that falls off; prefer items whose numbers scale with boons or your damage stats (the tooltip icon shows which).
- **Reason**: Spirit power boosts every ability and every spirit-scaling item you own or will buy; boon-scaling items keep growing with your level.
- **Checkable facts**: +10 SP on a 0.9× ability = +9 damage: matches (`ontology/mechanics/formulas.md` §2.2). Spirit Shielding 300 + 5/boon (350 at 10 boons): matches (`out/items.md`). Boon cap 35: matches (35 boons, `ontology/mechanics/economy_and_slots.md`).
- **Who says it**: 1 author (single source): Midknight [itemize-video]; 0 post-patch.
- **Who disagrees**: none found.

### Few items actually trigger on melee
- **Principle**: Melee builds converge on one core (named: Melee Charge, Lifestrike, Point Blank, Hunter's Aura, Colossus, Spirit Strike, early Bullet Resist Shredder); among T1-T2 only Spirit Strike and Bullet Resist Shredder help melee.
- **Reason**: Only six items trigger on melee hits (three of them upgrade into the other three); weapon-damage or resist items help melee only as a side effect.
- **Checkable facts**: Melee Lifesteal → Lifestrike, Spirit Strike → Spirit Snatch, Melee Charge → Crushing Fists: matches (`ontology/mechanics/economy_and_slots.md`).
- **Who says it**: 1 author (single source): Melee Infernus [yt-GIRquG8svd8]; 1 post-patch.
- **Who disagrees**: none found.

## Selling, slots and the shop
**How to recognise it**: slots full (9 base, up to 12 after enemy Walkers fall), or you are about to walk to a shop. Sources give no soul threshold for selling.

### When slots fill, sell what has the least value left
- **Principle**: Sell a weak utility item (a small shield item) or an early tempo item (Fury Trance) to make room, not the item that scales your whole kit (a radius item).
- **Reason**: Tempo items were bought for an early spike and are meant to be sold (Reddit user); a radius item keeps multiplying your abilities (pot_dl).
- **Checkable facts**: sell-back returns 50%: matches (`ontology/mechanics/economy_and_slots.md`).
- **Who says it**: 2 authors (some): pot_dl [yt-J_4lqe2WleQ], Reddit user [rd-1yhc3om c:19txk4q611jkx]; 2 post-patch.
- **Who disagrees**: none found.

### Do not walk to base to shop; base only when low
- **Principle**: Buy at a lane or secret shop instead of walking to base; go back only below about 50% HP or when you need a full reset. Farm front to back along your route.
- **Reason**: A base trip wastes ~20 s of farm or fight and leaves teammates alone; above half HP you can heal from grapes or minions.
- **Checkable facts**: "50% HP rule" and "~20 s wasted": not in our pages. Neutral/secret shop exists on the map: matches (`ontology/mechanics/macro.md`).
- **Who says it**: 2 authors (some): pot_dl [yt-_vn3iy98W3Q], Nik Krajnc (coach) [yt-u_Sieyq31sQ]; 1 post-patch.
- **Who disagrees**: none found.

### Leave the shop zone right after buying cooldown reduction
- **Principle**: Buy, then leave the shop area at once.
- **Reason**: Cooldown reduction from a new item only starts applying once you leave the shop/refund area.
- **Checkable facts**: CDR starts on leaving the shop zone: not in our pages (`ontology/mechanics/macro.md` lists `citadel_shop_reset_time` 10 with unknown meaning).
- **Who says it**: 1 author (single source): Dreamer [yt-yEIh0cOCwYI]; 0 post-patch.
- **Who disagrees**: none found.

## General play: fights, spikes and tempo
**How to recognise it**: any fight or the moment before one. Scoreboard cues: who just bought an item or levelled (spikes), which enemy ultimates/items are up, how many players each side has alive.

### Play spike to spike
- **Principle**: When you hit a power spike (ability point, item, 4.8K threshold) it is "your turn": use it at once (fight, take tower damage, steal camps), then farm the next one; between spikes respect the enemy's turn. Learn your own spikes first, then other heroes'. Gun carries whose first spike is a T4 stay in side lanes and fight less early.
- **Reason**: A spike is worth most the moment you get it and fades as others reach theirs; spike plus correct execution is what creates and recovers leads. Windows differ per matchup (strong-early heroes have long gaps later; Wraith and Lady Geist peak at their tier-2 ability).
- **Checkable facts**: 4.8K spirit investment is a spike: matches (`ontology/mechanics/economy_and_slots.md`). Tier-2 ability spike ~2,600 souls: not in our pages (2,600 is an ability-point threshold, `ontology/mechanics/economy_and_slots.md`, but "tier-2 ability" timing is not stated). Shiv's knife-max point 200-300 souls away: not in our pages.
- **Who says it**: 4 authors (widely repeated): AVG [yt-wQCYfKbIkW4], ftFades [yt-SntfDJYhb5Y], Reddit user [rd-1yc1mxr c:19tm3osw1k938], BasimZB [yt-1pnA523Or_w] (bare); 3 post-patch.
- **Who disagrees**: none found (ftFades calls tempo the biggest skill gap in the game).

### Keep stamina and damage cooldowns in reserve until the fight
- **Principle**: Do not spend your movement ability or your stamina to enter a fight, keep at least two stamina (one dash-jump) when engaging and never drop below one while crossing the map; get height with wall jumps, bounces and ziplines. Likewise do not burn damage cooldowns on waves or camps when a fight may start; shove with gun and melee. Only very fed, with every enemy accounted for, commit everything on an isolated target.
- **Reason**: Stamina and cooldowns left when a fight starts decide both your damage and whether you can escape; lurking enemies punish an empty bar (MikeSwift, AShires); spent abilities leave you weak if the fight starts (Dreamer).
- **Checkable facts**: none (the stamina numbers are AShires' personal rules).
- **Who says it**: 4 authors (widely repeated): AShires [yt-tqdUnJ0W9s4], MikeSwift [yt--k9wju_Q_pA], HERESY [think-eternus-heresy] (bare: wall jumps), Dreamer [yt-yEIh0cOCwYI]; 1 post-patch.
- **Who disagrees**: none found.

### Punish the window after a key cooldown
- **Principle**: Bait out the enemy's signature trade/escape/defence cooldown, then commit everything while it is down; while it is up, keep distance and do not take the trade. Identify the one cooldown that matters per hero.
- **Reason**: These abilities have long cooldowns, so once spent the hero has no escape or trade tool and is easy to punish; many newer heroes are countered this way rather than by items (Paz).
- **Checkable facts**: Paige Plot Armor 28 s, Rem Tag Along 40 s, Sinclair Spectral Assistant 40 s, Ivy Stone Form 40 s, Wraith teleport 50 s with -32 s at T3, Abrams Shoulder Charge 33 s, Calico bombs 14 s: matches (`out/heroes/paige.md`, `rem.md`, `sinclair.md`, `ivy.md`, `wraith.md`, `abrams.md`, `calico.md`). Venator shotgun miss gives 23 s: differs: source says 23 s, our page says Gutshot cooldown 20 s (`out/heroes/venator.md`).
- **Who says it**: 2 authors (some): DuckFilms [yt-f4s_56MZ2H8], Paz [yt-X5KmzW3tbYI]; 1 post-patch.
- **Who disagrees**: none found.

### Play the fight to your hero's role
- **Principle**: A squishy damage hero without its escape or cleanse waits on the edge and picks the killable backliner instead of diving the tank or an active silence zone; backliners do not commit deep while enemy cooldowns are up, letting the frontline soak them, and switch targets the moment one escapes. Engage heroes commit their engage.
- **Reason**: Going in without escape on a squishy hero means instant death; going deep early splits the fight and you take every enemy ability alone.
- **Checkable facts**: none.
- **Who says it**: 2 authors (some): AVG [yt-wQCYfKbIkW4], Nik Krajnc (coach) [yt-u_Sieyq31sQ]; 1 post-patch.
- **Who disagrees**: none found.

### Commit together to a weak plan rather than half the team
- **Principle**: When the team is split on going in, commit together even to a bad call.
- **Reason**: Hesitation means dying one by one (Danscara lost a fight while holding three Rejuvenator credits).
- **Checkable facts**: Rejuvenator gives instant-revive credits (one per ally, so three credits is possible): matches (`ontology/mechanics/macro.md`).
- **Who says it**: 2 authors (some): HERESY [think-eternus-heresy], Danscara [farm-danscara]; 0 post-patch.
- **Who disagrees**: none found.

### Down players: stop fighting, even when ahead (players dead)
- **Principle**: State: your team is down numbers (e.g. 4v6), even if ahead in souls. Stop fighting; give up an objective or even a Walker rather than take a 5v6 under their Walker or trickle in.
- **Reason**: Fights are a numbers game; even a favourable trade puts your richer players on long timers, stops their farming and lets the enemy take jungle and recover.
- **Checkable facts**: richer players respawn later: matches (`ontology/mechanics/macro.md`, +6 → +22 s).
- **Who says it**: 1 author (single source): DuckFilms [yt-gwEul-FAWUk]; 1 post-patch.
- **Who disagrees**: none found.

### Take secure solo kills when the other enemies are visible
- **Principle**: Take 1v1s you can win when the rest of the enemy team shows far away on the map; prefer 1v1s against gun carries if your kit cripples fire rate.
- **Reason**: A solo kill pays more of the bounty to you alone than a shared kill; seeing the others makes it safe.
- **Checkable facts**: solo kill pays 125% of the bounty: matches (`ontology/mechanics/macro.md`). "Shared kill pays 100%": differs: source says 100% split between two, our page says 115% team total for two participants (`ontology/mechanics/macro.md`).
- **Who says it**: 1 author (single source): fatc_dl [yt-vN2POqkv0fk]; 0 post-patch.
- **Who disagrees**: none found.

### Check the scoreboard for enemy items before committing your ultimate
- **Principle**: State: your ultimate is ready. Look at enemy items (Tab) before using it.
- **Reason**: An unseen curse-type item cancelled his ult and left him useless in the fight.
- **Checkable facts**: Cursed Relic interrupts: matches (`ontology/mechanics/channels_and_interrupts.md`).
- **Who says it**: 1 author (single source): AShires [yt-tqdUnJ0W9s4]; 0 post-patch.
- **Who disagrees**: none found.

### Break line of sight against tethers, drains and charged shots
- **Principle**: Play around cover and break line of sight when a tether/drain/chain is on you or a charged shot is ready.
- **Reason**: Breaking line of sight ends the effect (Bill's ult chains, Lady Geist's drain, Lash's heal-back, Violet's stun) and denies charged-shot procs (Grey Talon waits for an open line).
- **Checkable facts**: which effects break on line of sight: not in our pages.
- **Who says it**: 1 author (single source): DuckFilms [yt-f4s_56MZ2H8]; 0 post-patch.
- **Who disagrees**: none found.

### This patch rewards early and mid-game tempo (clock: lane and first rift)
- **Principle**: State: current patch (December 2026). Draft heroes with strong early/mid flat-damage spikes, win lane, play the first rift.
- **Reason**: Lane control pays more, heroes have less HP and more gun growth so it is easier to die in lane, solo side objectives pay more, and comeback mechanics were cut, so falling behind is harder to recover.
- **Checkable facts**: solo Walker 1,838 souls: matches (`ontology/mechanics/macro.md`, 1,837.5). 80% of comeback souls of a player 20% above average go to the two poorest: matches (`ontology/mechanics/macro.md`). Paradox base HP 695: matches (`out/heroes/paradox.md`). First kill per player +50: not in our pages (only the total, +175, `ontology/mechanics/macro.md`). Trooper +10% damage to heroes, +4% base gun, +5% bullet growth per boon: not in our pages.
- **Who says it**: 1 author (single source): POSHYPOP [yt-kpXw-CsLp2o]; 1 post-patch.
- **Who disagrees**: none found.

## General play: farming and economy
**How to recognise it**: no fight on, or between fights. Scoreboard cues: your souls vs the lobby, which lanes are free, clock (sinners from 8:00, Urn from 10:00).

### Keep farming between fights; souls and objectives beat KDA
- **Principle**: After lane, make as many souls as you can while still showing up to the important fights; everyone farms between fights, whatever the role; balance farming and fighting at your hero's point (Wraith toward farm, Drifter and Vindicta toward fight). A 10/0 player who does not farm or take objectives can lose.
- **Reason**: Souls are your agency, the main resource; falling too far behind means you cannot fight or contest; objectives do not respawn but enemies do. Farming heroes win through items, fighting heroes by turning strength into the enemy's lost farm.
- **Checkable facts**: none numeric.
- **Who says it**: 5 authors (widely repeated): Eskay [yt-mOyPbucB8NI], Reddit user [rd-1yazqwb c:19tonalcrjbk5], Reddit user and Reddit user [rd-1ybvb01], AVG [fight-or-farm-avg]; 4 post-patch.
- **Who disagrees**: none found (AVG warns not to over-generalise the farm/fight split).

### Waves first; jungle fills the gaps
- **Principle**: Farm priority: lane waves, then sinner's sacrifices, then jungle camps, then boxes. Farm side lanes when free and use jungle only while lanes are busy or pushed; leads come from pushing waves and fighting between them, not sitting in your jungle. Watch the minimap so a far trip does not cost you a wave. Late, a high-damage carry takes nearby camps before sinners; a team-fight hero stays with the team.
- **Reason**: Troopers pay more than boxes and jungle, and a missed wave also hits your Guardian/Walker; sinners take the same time at 8 or 30 min while camp clear speed grows with your damage; pure jungling only works where opponents do not punish (around mid game a kill is worth about 1,000 souls).
- **Checkable facts**: kill worth ~1,000 souls mid game: matches at ~16:00 (base 200 + 50/min, `ontology/mechanics/macro.md`). Sinner's Sacrifice from 8:00, value grows +1.5%/min: matches (`ontology/mechanics/macro.md`). Waves pay most: not in our pages as a comparison.
- **Who says it**: 4 authors (widely repeated): Reddit user [rd-1y61u5z c:19t7zgdnonght], Rgpenguin [yt-Cw9C_NjaWPE], Metro Deadlock [yt-sY0iicBlgcs], fineokay [yt-rFwmwQkhpl8]; 2 post-patch.
- **Who disagrees**: none found.

### Clump camp creeps and parry them
- **Principle**: Pull camps from range or with line of sight so creeps bunch up, then hit them all at once with AoE or melee; parry the clump and re-parry on cooldown (not with Rebuttal). With Cultist Sacrifice, consume the lone big creep of a mixed camp.
- **Reason**: More creeps per hit clears faster; parried creeps take bonus damage; seconds saved per camp add up.
- **Checkable facts**: parried creeps take bonus damage: not in our pages (`ontology/mechanics/damage_and_stacking.md` notes a 30% parry bonus without saying if it applies to creeps).
- **Who says it**: 4 authors (widely repeated): Metro Deadlock [yt-sY0iicBlgcs], AShires [ashires-macro], HERESY [think-eternus-heresy], Paz [lane-guide-paz]; 0 post-patch.
- **Who disagrees**: Metro Deadlock argues against using Cultist Sacrifice on one of three equal creeps.

### Souls belong on the hero who scales with them
- **Principle**: Let carries pick up soul bags (otherwise a tank/support, not a less reliable utility player); the two side laners absorb most souls. If the planned carry keeps dying, take the side lane yourself and switch to damage items.
- **Reason**: Souls are worth most on the hero who scales with them; a utility build cannot carry.
- **Checkable facts**: none.
- **Who says it**: 3 authors (some): Rgpenguin [yt-Cw9C_NjaWPE], Paz [yt-2nnVJR_gCqM], Reddit user [rd-1yazqwb]; 3 post-patch.
- **Who disagrees**: none found.

### Pick farm routes where resources sit close together
- **Principle**: Route through clustered resources (the triple sinners by the tower, a four-camp loop) and minimise walking.
- **Reason**: Travel is a large share of clear time; seconds per camp add up to thousands of souls a game.
- **Checkable facts**: none.
- **Who says it**: 1 author (single source): Metro Deadlock [yt-sY0iicBlgcs]; 0 post-patch.
- **Who disagrees**: none found.

### Crates matter more later in the game (clock: late mid game on)
- **Principle**: State: clock. Crates matter less in lane and more later; heavy crates especially in late mid and late game.
- **Reason**: Crate souls at spawn were cut and moved into per-minute growth.
- **Checkable facts**: crate souls grow per minute: matches (`ontology/mechanics/macro.md`, small 18 + 2/min, heavy 36 + 4/min). Sinner's Sacrifice 80 + 1% max HP per hit: not in our pages.
- **Who says it**: 1 author (single source): HERESY [yt-l5wKOegakd4]; 1 post-patch.
- **Who disagrees**: none found.

## General play: map, vision and team
**How to recognise it**: any time. These are habits, not reactions to a scoreboard number.

### Call what you see and say the plan
- **Principle**: Call missing enemies, enemy ults used, urn and buff spawns, pivotal objectives (mid boss, sieges) and the plan; ask whether a teammate needs to buy before starting a fight and say where you will farm.
- **Reason**: At least one teammate will have forgotten (HERESY says a worse draft was won only through calls); you do not want to fight while a teammate holds unspent souls (Dreamer).
- **Checkable facts**: none.
- **Who says it**: 5 authors (widely repeated): HERESY [think-eternus-heresy], Paz [lane-guide-paz], Reddit user [reddit-macro-not-counters c:19trln1bncd0g], AVG [yt-wQCYfKbIkW4] (bare), Dreamer [yt-yEIh0cOCwYI]; 1 post-patch.
- **Who disagrees**: none found.

### What reveals you on the minimap
- **Principle**: To stay hidden for an ambush, do not shoot minions and avoid being hit by them. Weapon damage to heroes also reveals you; a barrier absorbing trooper or weapon damage does not reveal you or put you in combat, so you keep out-of-combat regen while farming behind it.
- **Reason**: Reveal and combat state come from damage taken/dealt; barrier damage does not count.
- **Checkable facts**: minion contact reveals; barrier damage does not reveal or start combat: not in our pages.
- **Who says it**: 3 authors (some): Dreamer [yt-yEIh0cOCwYI], Reddit user [rd-1yik0a9 c:19tz8fhy4z140], Reddit user [rd-1yik0a9 c:19u0e3f90yjqb]; 2 post-patch.
- **Who disagrees**: none found (Reddit user calls the test half-done).

### Check abilities' objective damage before relying on them to push
- **Principle**: Some abilities deal reduced damage to objectives (e.g. Hyper Beam), so check before planning pushes around a hero's spells.
- **Reason**: Per-ability objective damage modifiers exist and change by patch.
- **Checkable facts**: Sinclair bolts' 50% objective reduction reverted: not in our pages.
- **Who says it**: 2 authors (some): Reddit user, Reddit user [rd-1ybmkrq]; 2 post-patch.
- **Who disagrees**: none found.

### Ban the strongest hero of the patch, not your counters
- **Principle**: State: ban phase. Ban the strongest meta hero (at the time Geist (?) or Wraith).
- **Reason**: You can dodge a counter by playing another lane; you cannot stop a hero like Wraith getting strong, whereas tanky heroes can at least be stopped from doing things.
- **Checkable facts**: none.
- **Who says it**: 1 author (single source): AShires [yt-sbHLsjvtn-A]; 0 post-patch.
- **Who disagrees**: none found (argues against League-style counter bans).

### For split pushing, pick heroes whose summons push on their own
- **Principle**: For ratting objectives, pick heroes whose summons walk lanes and hit troopers and towers (Graves).
- **Reason**: Summons apply pressure without you being there.
- **Checkable facts**: Graves summon ~15 s cooldown, 2 melee creeps: differs: source says ~15 s and 2 creeps, our page says Jar of Dead has 4 charges, 13 s charge delay, 4 Deadheads (`out/heroes/graves.md`).
- **Who says it**: 1 author (single source): Reddit user [rd-1ybmkrq]; 1 post-patch.
- **Who disagrees**: none found.

### Go into each game with a focus
- **Principle**: Pick defined focus areas for the game (e.g. poke hard in lane) and keep asking yourself questions.
- **Reason**: A defined focus keeps you off autopilot.
- **Checkable facts**: none.
- **Who says it**: 1 author (single source): Nik Krajnc (coach) [yt-u_Sieyq31sQ]; 1 post-patch.
- **Who disagrees**: none found.

