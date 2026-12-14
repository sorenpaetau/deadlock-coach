# Situations: Principles that hold in every state (how to think about buying and playing)

> **How to read the source lines** (recounted 2026-12-13 by `data_tools/recount_sources.py`, after
> `playbook/REDTEAM.md`). Each "Who says it" gives two separate figures: *named creators* (video channels and
> written guides; how many published after the change the reason depends on, 2026-11-26 or, for the Rift,
> 2026-11-30; how many state a rank in the source header, which is unverified and often the title describing the
> player shown) and *Reddit commenters* with the number of threads they came from. A thread counts once toward
> independence. The grade counts named creators only: widely repeated 4+, some 2-3, single source 1, Reddit only
> 0; Reddit comments support a grade but never raise it. A **Reason check** marks a stated reason that our fact
> pages do not support; the principle is kept so you can see that guides say it.

Opinion layer. Paraphrased from creator videos, written guides and Reddit (see `playbook/sources.md`, Run 4 and Run 5 tags `yt-<id>` / `rd-<postid>` and older tags). "(new in Run 5)" marks principles added in Run 5. Index: [situations.md](../situations.md).

These rows were tagged as true in every state. Where a principle really depends on a state (behind/ahead, enemy comp, clock, your hero type), the principle says which, so the index can cross-reference it. Fact checks cite `ontology/mechanics/*.md`, `out/items.md` and `out/heroes/*.md` (game build 6913).

## Buying philosophy
**How to recognise it**: every shop visit. No threshold; applies whenever you have souls to spend.

### Use a proven build as a menu, adapt it in the match, know why each item is there
- **Principle**: Start from a build by a player you trust (or a popular build, read its labels), keep the items that clearly raise your impact, and deviate for counters and for the lane in front of you. Know what every item in it does for your kit; do not copy the meta build item for item.
- **Reason**: Counter-buys answer what is actually threatening you, which is only known inside the match (AVG); counter-buying transfers across heroes while full builds do not (Reddit user); an identical meta build is predictable and easy to counter-build (MikeSwift); adapting to the enemy's strengths/weaknesses and your own kit is what wins the matchup (POSHYPOP: e.g. lean spirit vs thin hitboxes, gun vs big-hitbox high-HP lanes). A lost lane snowballs into poorer farm and no split pushing, so counter the lane in front of you (AndrewChicken). Auto-generated "win rate" builds string high-win items together with no context, and items for a playstyle you do not play are wasted (Nightlyy). A build's item timings assume top-level farm speed, so slower farmers should favour items that are easy to get value from (Reddit user [rd-1yfzvob c:19ttjgt40ynyc]).
- **Checkable facts**: none numeric. (Our own data, not an author: in `build-adherence`, close followers bought ~36% of what their build lists, i.e. builds are used as menus.)
- **Who says it**: widely repeated: 7 named creators (6 after 2026-11-26, 2 state a rank) + 3 Reddit commenters (3
  threads): AVG [yt-wQCYfKbIkW4], MikeSwift [yt--k9wju_Q_pA], Reddit user [reddit-start-building c:oxlfeqp],
  POSHYPOP [yt-nkpDMW4bi9Y], Eskay [yt-mOyPbucB8NI], WhichWireDL [yt-7LJTu0xNcIw], AndrewChicken [yt-d1csS3QTzFU],
  Nightlyy [yt-m2AAaMPxBAA], Reddit user [rd-1y5hfg0 c:19t6o7uzvhwtc] (bare), Reddit user [rd-1yfzvob
  c:19ttjgt40ynyc].
- **Who disagrees**: on degree only: AVG says follow the build roughly left to right; POSHYPOP, WhichWireDL, MikeSwift, AndrewChicken and Nightlyy argue against building a popular list left to right every game. Tangerine [yt-zjnLopdtpdg] says not to overthink items at all, map play matters more (no reason given; see "Fundamentals decide more than item choices").

### Fit items to what your hero can actually use
- **Principle**: Buy along your hero's scaling and kit: no raw spirit power on a hero whose abilities barely scale with it (take gun/HP plus utility spirit items), no proc item you cannot reliably trigger, build-up items only with high per-shot build-up or fire rate, and do not force an off-role build because it "counters" the lane. Heroes with built-in cooldown refunds get extra value from active items.
- **Reason**: An unproccable or unscaled stat gives nothing (Reddit user: Spirit Burn early; Piggy: Rat King); fire rate is the only way to apply build-up faster (Midknight); the counter only works if your hero can do it, so lean on the kit's real strengths (POSHYPOP, WhichWireDL: build around what makes the hero annoying and its soul needs, and a build needing 70,000+ souls never comes online); kit cooldown refunds also hit items (Eskay). Read the stat sheet: lifesteal is worth less on a hero with reduced lifesteal effectiveness, and health items feed abilities that scale with max HP (Vezdav). Melee builds need high base HP, good boon HP growth, a gap closer and sustain; spirit-scaled melee adds little late and low HP leaves no margin for parried melees (purplebunz). A close-range kit gains little from long-range items like Sharpshooter, since enemies escape at range (Reddit users [rd-1y5hfg0]). Lifesteal type should follow damage type: Infuser on spirit, Vampiric Burst on gun, Leech only for true hybrids (fineokay, bare).
- **Checkable facts**: Rat King's barrier scales off max HP and ignores resists: matches (`out/heroes/rat-king.md`, Royal Pestments 15% max HP, "does not benefit from resists"). Rat King lifesteal effectiveness 75%: matches (`ontology/mechanics/healing_and_antiheal.md`; `out/heroes/rat-king.md` quirks 0.75). Violet's ability 1 cuts item cooldowns at half the ability rate: matches (`out/heroes/violet.md`). Violet's ability 1 has an 8 s cooldown: differs: source says 8 s, our page says 22 s with 2 charges and 7 s charge delay (`out/heroes/violet.md`). 12 item slots: matches (`ontology/mechanics/economy_and_slots.md`, 9 base + 3 flex). Build-up per shot varies by hero: not in our pages. Paige heavy melee scales 0.5× spirit power: differs: source says 0.5×, our page says +0.45 heavy melee per SP (`ontology/heroes/paige.md`). Paige worst starting HP: differs: our page has Paige 650 HP, 43rd of 45 (Mina 630 is last) (`ontology/heroes/paige.md`, `mina.md`). Paige 4th-worst HP boon growth: not in our pages (+33 HP per boon is, `ontology/heroes/paige.md`). Boons go to 35: matches (`ontology/mechanics/economy_and_slots.md`). Infuser 75% spirit lifesteal + 30 SP, Vampiric Burst 75% bullet lifesteal + 34% fire rate, both 30 s cooldown: matches (`out/items.md`).
- **Who says it**: widely repeated: 8 named creators (4 after 2026-11-26, 3 state a rank) + 3 Reddit commenters (2
  threads, up to 2 from one): Piggy [yt-Wc1Se8e2gzU], Reddit user [rd-1y76i38 c:19tmtzruekfgk], Midknight
  [yt-3vrr5wzCAbQ], POSHYPOP [yt-nkpDMW4bi9Y], WhichWireDL [yt-7LJTu0xNcIw], Eskay [yt-mOyPbucB8NI], Vezdav
  [yt-10KR0H9Ef8g], purplebunz [yt-ww1W4N6_tsU], Reddit user [rd-1y5hfg0 c:19t6svmyozj34], Reddit user [rd-1y5hfg0
  c:19t6slcnt4nz9], fineokay [yt-zY3FIfvOQ2g] (bare).
- **Who disagrees**: Reddit user [rd-1y5hfg0 c:19t6tfn61szfl]: builds should follow your playstyle more than the hero; a range item still makes sense if you use a close-range hero for ult snipes and lane poke.

### Build small to big; buy the component first; do not bank for a T4
- **Principle**: Buy cheap items and components that upgrade into what you want later, rather than saving for one expensive item; do not sit on souls for a T4 in lane. Order purchases cheap to expensive. Rough clock from one source: Tier I decides lanes, Tier III is the mid-game spike, Tier IV usually after ~20 min.
- **Reason**: Per soul, T1-T2 items are the most stat-efficient; builds only go past T2 because slots run out (Midknight). The component's cost counts toward the upgrade, so you are strong along the way and its souls are not wasted (WhichWireDL, Deadlock Bible, Midknight). Note: the upgrade inherits the component's stats, it does not add them on top (WhichWireDL).
- **Checkable facts**: tier costs 800/1,600/3,200/6,400: matches (`ontology/mechanics/economy_and_slots.md`). An upgrade consumes the component and you pay the difference: matches, tagged [inferred] (`ontology/mechanics/economy_and_slots.md`). Upgrade inherits rather than adds the component's stat (Opening Rounds' velocity): not in our pages. "T1 is best value per soul": not in our pages. "T4 after ~20 min": not in our pages (our own eternus-25 data: median first T4 ~22.4 min).
- **Who says it**: some: 3 named creators (2 after 2026-11-26, 0 state a rank): Midknight [itemize-video],
  WhichWireDL [yt-7LJTu0xNcIw], Deadlock Bible editorial team [bible-souls].
- **Who disagrees**: partly Dreamer [yt-QpUUlNRkZMM]: later in the game, rush impactful T4 actives rather than small damage-amp items (see "Own active items and practise them").

### Reach 4,800 souls spent in each category you rely on
- **Principle**: Treat the first 4,800 souls spent in a category (weapon, vitality, spirit) as a power spike. Plan the build to reach it in every category you depend on (a gun build still puts just enough into spirit), do not park at 3,200, and count the distance: the item that completes 4,800 buys its own stats plus the spike.
- **Reason**: The 3,200 to 4,800 step is the largest single investment-bonus jump in every category, so that 1,600-soul step is one of the best deals in the shop; later steps still help but far less per soul (Hitscan: about 57 souls per weapon-damage point on that step vs 200-457 afterwards). Investment bonuses and many stats have diminishing returns, so the first 4.8k in a non-main category gives more per soul than piling more into one (Nightlyy). A spirit farm hero (Seven) builds to the spirit 4.8k first, then gun or vitality by situation (Humble Pendant, bare).
- **Checkable facts**: Weapon 18 → 46, Vitality 20 → 38, Spirit 19 → 38 at 4,800: matches (`ontology/mechanics/economy_and_slots.md`). Weapon 800 → 9%, max 115% at 28,800: matches (same file). ~57 souls per point on the 3,200-4,800 step: matches (1,600 / 28, `ontology/mechanics/formulas.md` §5 table). Base 50 weapon damage becomes 72 at +46%: matches within rounding (50 × 1.46 = 73, additive model, `ontology/mechanics/formulas.md` §1.2). Haze buys spirit early because her ammo scales with spirit power: matches (`ontology/mechanics/formulas.md` §6 lists Haze clip under SpiritScaling). Surge of Power is a T3: matches (`out/items.md`). 9 base slots + 3 from enemy Walkers: matches (`ontology/mechanics/economy_and_slots.md`). Half refund after leaving the shop: matches (sell ratio 0.5, same file). Full refund on undo before leaving the shop: not in our pages. "Valve said maxing one tree is not optimal": not in our pages. Spirit +38 at 4.8k, and doubling to +76 needs over 4× the investment: matches (+75 at 22,400 = 4.7×, `ontology/mechanics/economy_and_slots.md`).
- **Who says it**: widely repeated: 5 named creators (4 after 2026-11-26, 0 state a rank): Midknight
  [itemize-video] (WhichWireDL [yt-7LJTu0xNcIw] repeats it with his own example, counted under Midknight), Hitscan
  [yt-UDgvtNz5TdU], Deadlock Bible editorial team [bible-souls], Nightlyy [yt-m2AAaMPxBAA], Humble Pendant
  [yt-7O_6-WAqi88] (bare).
- **Who disagrees**: none found.

### A multiplier item is worth what it multiplies (cooldown, duration)
- **Principle**: Buy flat stats first and add multipliers (cooldown reduction, duration) once there is a lot to multiply: several active or cooldown items, or one maxed key ability you want up all the time. Superior Duration also lengthens active items; Transcendent Cooldown's extra over Superior Cooldown is mostly item cooldown reduction, so it needs about four actives (or three plus cooldown passives).
- **Reason**: A % multiplier only multiplies what you already have (Midknight). With duration and cooldown both, a maxed self-buff covers its own cooldown (Prez); Transcendent costs +3,200 souls for 5% more ability CDR, so the value is the item CDR (Rgpenguin, SpookiShow); Superior Duration extends Vampiric Burst / Unstoppable too (Tinjus).
- **Checkable facts**: Superior Cooldown 20%, Transcendent 25% ability and 25% item CDR: matches (`out/items.md`). +3,200 souls for the upgrade: matches (T3 3,200 → T4 6,400, `ontology/mechanics/economy_and_slots.md`). Superior Duration affects items: matches (`out/items.md`, "abilities and items"). "20% CDR ≈ 20% more casts": not in our pages (arithmetic gives 1/0.8 = 25% more casts; `ontology/mechanics/damage_and_stacking.md` says CDR stacks diminishingly). Rat King barrier 15% base and 15% bullet-return chance: matches (`out/heroes/rat-king.md`).
- **Who says it**: widely repeated: 5 named creators (4 after 2026-11-26, 1 state a rank): Midknight
  [yt-3vrr5wzCAbQ], SpookiShow [yt-Mb5HddaRRxU], Rgpenguin [yt-Cw9C_NjaWPE], Tinjus [yt-zHpRmHf_3Jo], Prez
  [yt-TS8dnbUZlV8].
- **Who disagrees**: on timing: SpookiShow says consider Transcendent earlier when the build has many cooldown items; Rgpenguin calls it overrated and buys it last.

### Tempo items win now and fall off; farm items buy time (depends on your hero type)
- **Principle**: State: your hero type and the next fight. Tempo/snowball heroes buy items that win fights now (Stalker, Headshot Booster, early Spirit Shielding, a component like Extended Magazine) and use them; scaling farmers buy farm-speed items early (Cultist Sacrifice, Tesla Bullets, Ricochet) then general items. Anyone can make a tempo buy just before a rift. A cheap early DPS active like Fury Trance is a tempo item to sell later.
- **Reason**: Tempo items are strong at once but fall off; farm items get a scaling hero to its items sooner; rift fights swing games (Midknight). Fury Trance is cost-effective early damage for right-click heroes, sold to free the slot (Reddit user).
- **Checkable facts**: Cultist Sacrifice gives extra NPC damage and extra souls on sacrifice: matches (`out/items.md`, 170% bonus souls, +30% weapon damage vs NPCs).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 1 state a rank) + 1 Reddit commenter (1
  thread): Midknight [yt-3vrr5wzCAbQ], Reddit user [rd-1yhc3om c:19txk4q611jkx].
- **Who disagrees**: none found.

### Own active items and practise them
- **Principle**: Budget at least one active item and keep actives in the build even if you forget to press them. Early, a cheap active with real base damage (Cold Front) beats small raw spirit items; later, an impactful T4 active beats a small damage amp.
- **Reason**: Actives are strong and some change how a hero plays (Vyper with Split Shot), so using them is a core skill (Midknight). Small early spirit stats barely move ability damage, while one Cold Front cast out-damages several ability ticks and adds spirit resist (Dreamer). Bind actives to a comfortable key: an active you never press is souls wasted (Nightlyy).
- **Checkable facts**: Cold Front has base damage and spirit resist: matches (`out/items.md`, 95 + 0.465×SP, 6% spirit resist). Kudzu tick 10 → 14 with Extra Spirit: not in our pages.
- **Who says it**: widely repeated: 4 named creators (2 after 2026-11-26, 0 state a rank): Midknight
  [itemize-video], Deadlock Bible editorial team [bible-souls] (bare "budget one active"), Dreamer
  [yt-QpUUlNRkZMM], Nightlyy [yt-m2AAaMPxBAA].
- **Who disagrees**: on "keep actives even if you forget to press them": see "If you cannot time actives yet, take passives" (4 authors, Run 5).

### If you cannot time actives yet, take passives (new in Run 5)
- **Principle**: If you rarely use or misuse actives, prefer passive versions (Indomitable over Unstoppable), skip parry items (Counterspell, Rebuttal) if you do not parry, and drop actives you keep forgetting (e.g. Cultist Sacrifice (?)), even if the build looks worse on paper. Do not buy Dispel Magic, Cursed Relic or Knockdown just to press on cooldown.
- **Reason**: Top-player builds assume the skill to time actives; a misused active gives nothing while a passive works anyway (Reddit user); an item you do not use adds nothing to your playstyle (Reddit user); Counterspell is skill-gated and many players forget they own it (Paz).
- **Checkable facts**: none numeric.
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank) + 3 Reddit commenters (1
  thread): Reddit user [rd-1yfzvob c:19ttk1g6tt3uq], Reddit user [rd-1yfzvob c:19ttis70f5via], Reddit user
  [rd-1yfzvob c:19u12p8exj2rl] (bare), Paz [yt-X5KmzW3tbYI] (Counterspell only).
- **Who disagrees**: Midknight [itemize-video]: keep actives in the build even if you forget to press them, since using them is a core skill (see "Own active items and practise them").

### Do not overvalue what the post-game graph can measure
- **Principle**: Utility items (Silence Wave, small shred) often give more than a damage item whose output shows in the damage graph; Torment Pulse is fine on real tanks but over-bought on mildly tanky heroes.
- **Reason**: Post-game damage graphs reward damage items with instant feedback; the value of CC and shred is real but hidden.
- **Checkable facts**: none.
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 1 state a rank): Midknight [yt--KOAn9KF2ls].
- **Who disagrees**: none found.

### Prefer the item that hits more enemies over the one that adds damage
- **Principle**: Between a raw damage item and an area/radius item (Mystic Expansion → Greater Expansion), take the radius; when slots are full, sell a weaker utility item rather than the radius item.
- **Reason**: Hitting more people is worth more than more damage on fewer; a bigger radius also stacks per-hit effects faster.
- **Checkable facts**: Greater Expansion upgrades from Mystic Expansion: matches (`ontology/mechanics/economy_and_slots.md`).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): pot_dl [yt-J_4lqe2WleQ].
- **Who disagrees**: none found.

### Do not pick items by raw win rate
- **Principle**: Compare an item only against items of the same price and read its win rate as "wins with its buyers", not proof it wins. By that method he skips Ricochet, Capacitor and Express Shot unless the hero gives a reason, and rates Active Reload the best value of the strong weapon items.
- **Reason**: Expensive items show high win rates because players already winning can afford them (Frenzy bought around 32 min on average), so raw win-rate lists are mostly price lists; stats show association, not cause (Hitscan). The auto-generated "win rate + website" builds at the top of the in-game browser string together high-win items with no context (e.g. a melee Drifter build with no melee items; Spellbreaker labelled anti-CC) (Nightlyy).
- **Checkable facts**: Active Reload 1,600, +25% fire rate for 7 s: matches (`out/items.md`). Lucky Shot one bullet in four for double damage: matches (`out/items.md`, 25% proc, +100%). Berserker up to +70%: matches (`out/items.md`, 7% × 10 stacks). Fleetfoot 1,600, +6% weapon damage: matches (`out/items.md`). Glass Cannon costs 13% health: matches (`out/items.md`). Win-rate figures by price: not in our pages (behaviour layer). Spellbreaker answers one big spirit hit, not CC: matches (`out/items.md`, next high spirit hit above 175 reduced 65%).
- **Who says it**: some: 2 named creators (2 after 2026-11-26, 0 state a rank): Hitscan [yt-UDgvtNz5TdU], Nightlyy
  [yt-m2AAaMPxBAA].
- **Who disagrees**: Deadlock Bible editorial team [bible-souls]: read pick rate and win rate together; high pick + high win is core, high win + low pick is a situational counter worth learning (the page itself warns low-pick high-win can be selection bias).

### Read a hero's win rate against how hard it is (new in Run 5)
- **Principle**: Complex heroes sitting around 45% is normal; simple heroes average about 50% at every rank. A simple hero whose win rate falls as rank rises is genuinely weak.
- **Reason**: Difficulty drags down hard heroes' win rates regardless of strength, while simple heroes give average players their full value.
- **Checkable facts**: Rat King 53% all ranks, 46% top 1% (Statlocker): not in our pages (behaviour layer, `stats/`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): Weaverstein
  [yt-v3Kk16Cq1LE].
- **Who disagrees**: none found (argues against reading raw all-ranks win rate as strength).

### Be open to builds the community calls unplayable (new in Run 5)
- **Principle**: Test dismissed builds yourself; in a slower, farm-heavy meta, late scalers get time to come online (example: Spirit Lady Geist was viable before top players tried it).
- **Reason**: Spirit Geist was dismissed as stat-padding that secures no kills, but she farms very fast and the farmier meta gives her the time.
- **Checkable facts**: Geist bomb buffed 10%: not in our pages.
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): October [yt-_s2FMTkSHfA]
  (states his own rank as around Emissary).
- **Who disagrees**: the high-rank consensus that only gun Geist is correct (as reported by October; no reasoned row).

### Fundamentals decide more than item choices (new in Run 5)
- **Principle**: For a climbing player, map, movement, farming, laning, timers and not dying before objectives matter far more than item choices; following a good build and knowing the 4.8k spike is enough to climb high.
- **Reason**: Items mostly give passive stats you learn by using them, and great items do nothing if your mechanics are poor (Reddit user, claims high Phantom / low Ascendant, climbed with few actives).
- **Checkable facts**: 4.8k in a category is a big stat spike: matches (`ontology/mechanics/economy_and_slots.md`).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank) + 1 Reddit commenter (1
  thread): Reddit user [rd-1yfzvob OP], Tangerine [yt-zjnLopdtpdg] (bare: map play matters more than items).
- **Who disagrees**: on degree: Reddit user [rd-1yfzvob c:19ttj075vqklc]: counterbuying is one of the most important parts of the game, so learn what items do and the three categories (though deep item study can wait); see also "Learn a short list of go-to counters".

### Choose ability points by whether the lane can kill you (lane state)
- **Principle**: State: early lane, behind or even. Take the survivability point (e.g. Abrams' passive for +200 max HP) if you are in kill range without it; otherwise rush the damage point.
- **Reason**: Neither order is right in general; it depends on whether the enemy lane can kill you.
- **Checkable facts**: Abrams passive first point gives 200 max health: matches (`out/heroes/abrams.md`, T1 Max Health 200).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): POSHYPOP [yt-nkpDMW4bi9Y].
- **Who disagrees**: none found.

### Late damage item by the fights you take (late game)
- **Principle**: State: late game. Ballistic Enchantment if you mostly take team fights, Berserker if you mostly take side-lane fights.
- **Reason**: Ballistic grows per hero hit by the imbued ability; Berserker reaches its cap regardless of count.
- **Checkable facts**: Berserker max ~70%: matches (`out/items.md`, 7% × 10). Ballistic ~60% with three heroes, ~80% with four: matches (`out/items.md`, 20% per stack).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 1 state a rank): Piggy [yt-Wc1Se8e2gzU].
- **Who disagrees**: none found.

### Imbue Surge of Power on your most reliable ability
- **Principle**: Put Surge of Power on a reliable ability whose cooldown is close to Surge's, not on a skillshot.
- **Reason**: A missed skillshot loses the imbue's spirit power and speed; a matching cooldown keeps the buff up.
- **Checkable facts**: Surge of Power cooldown 14 s: matches (`out/items.md`).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 1 state a rank): Sensu [yt-zxJyhMbDtmE].
- **Who disagrees**: none found.

### A hybrid build kills without waiting on cooldowns
- **Principle**: A gun + spirit hybrid lets you take kills without relying on ability cooldowns.
- **Reason**: Not depending on cooldowns for kills matters (no further reason given).
- **Checkable facts**: none for the advice. (Aside: respawn is longer when your souls are above average: matches, `ontology/mechanics/macro.md`, +6 → +22 s when 0-20% richer than the enemy average, from 10:00.)
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 1 state a rank): Adam [yt--15uvr9T5f0].
- **Who disagrees**: none found.

### In low-rank lobbies, build to act on your own (low rank)
- **Principle**: State: low or middle rank. As a support, pick a build that lets you deal damage and act alone (e.g. an early spirit item plus a damage item on Rem) rather than a purely team-dependent one.
- **Reason**: At lower ranks teammates can feed away a won game, so the result depends more on you.
- **Checkable facts**: none.
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): Deadlock Aura 2bStron9er
  [yt-7zxDcfTBLOI].
- **Who disagrees**: none found.

## Items named as good in almost any game
**How to recognise it**: any shop visit; these are claims that an item is a broad, low-regret buy. They are still opinion, and each is weighed against the counter-buying limits below.

### Dispel Magic is a default defensive buy
- **Principle**: Dispel Magic can be bought almost any game; it also clears enemy item debuffs and area effects listed as debuffs even while you stand in them. It is a broader answer than a narrow counter (e.g. a soft answer to Haze).
- **Reason**: Every hero has something in its kit or items that it removes, since it purges every non-ultimate negative effect; its 10% spirit resist keeps it useful when there is little to cleanse (HERESY); it heals and gives speed, enough to escape (Reddit user); it clears DoT stacks (Shiv knives, a fed Infernus' afterburn) and Slowing Hex on a movement hero, so click it in team fights (fineokay). Two post-patch Reddit users call Dispel (and cleanses generally) close to mandatory (bare).
- **Checkable facts**: purges all non-ultimate negative effects, 10% spirit resist, 52 s cooldown, heal + move speed: matches (`out/items.md`; `ontology/mechanics/removal_and_immunity.md`). Cooldown 45 s: differs: fineokay and October say 45 s, our page says 52 s (`out/items.md`). Removes all item debuffs: not in our pages. Scourge's aura counts as a removable debuff: not in our pages.
- **Who says it**: some: 3 named creators (0 after 2026-11-26, 2 state a rank) + 3 Reddit commenters (2 threads, up
  to 2 from one): AShires [ashires-counters], HERESY [optional-items], Reddit user [rd-1y9vh6e c:19tgn0fr3jpyc],
  fineokay [yt-zY3FIfvOQ2g], Reddit user [rd-1ygjfcv c:19tumdvzus0pv] (bare), Reddit user [rd-1ygjfcv
  c:19tumg4x8cn8i] (bare).
- **Who disagrees**: HERESY expected a rework. On the same page, "do not buy Dispel Magic ... just to press on
  cooldown" (the actives principle under buying philosophy) pulls the other way: a default Dispel is one of the
  0-2 counter slots before the match is read.

### Fury Trance: pop it after your abilities are spent
- **Principle**: Use self-limiting actives like Fury Trance only after spending all abilities; you can still chase by sliding with the bonus speed.
- **Reason**: Its silence does not matter while abilities are on cooldown, and its stamina lock does not matter if stamina is already spent.
- **Checkable facts**: Fury Trance silences you and locks stamina: not in our pages (`out/items.md` lists fire rate, move speed, spirit resist, 6.5 s, 18 s cooldown, no downside text).
- **Who says it**: Reddit only: no named creator + 3 Reddit commenters (1 thread): Reddit user, Reddit user, Reddit
  user [rd-1yhc3om].
- **Who disagrees**: the thread's OP called the item useless (not in our rows as a reasoned claim).

### Rebuttal is valuable through most of a match if you parry
- **Principle**: Rebuttal is a strong buy for anyone who parries often, best in lane (many melees thrown) and against heroes whose attacks guarantee parries (Viscous' puddle punch; Yamato combos with a stun).
- **Reason**: A parry already raises damage on the target, and Rebuttal adds a % damage boost to everything after it; % amps multiply all damage rather than adding to base (Midknight). Everyone melees, so one or two parries a game can win a kill and pay for it, and light melees are hard to parry without it; it fits almost any build, especially into light-melee spammers (fineokay).
- **Checkable facts**: +30% damage after a parry: matches (`out/items.md`). ~18-20% melee resist + 75 HP: matches (`out/items.md`, 18% / 75). Heal on parry: matches (`out/items.md`, damage parried as heal 100%).
- **Who says it**: some: 2 named creators (1 after 2026-11-26, 1 state a rank) + 1 Reddit commenter (1 thread):
  Midknight [yt--KOAn9KF2ls], Reddit user [rd-1y674tb c:19t898insvwhw], fineokay [yt-zY3FIfvOQ2g].
- **Who disagrees**: none found.

### Battle Vest and Enchanter's Emblem are worth it on nearly every hero
- **Principle**: These two T2 Vitality items are good buys on nearly every hero; Battle Vest is called arguably the best item in the game.
- **Reason**: Overstatted for their cost and useful to everyone.
- **Checkable facts**: none.
- **Who says it**: Reddit only: no named creator + 2 Reddit commenters (1 thread): Reddit user (both items), Reddit
  user (Battle Vest) [rd-1y674tb].
- **Who disagrees**: none found.

### Fortitude's whole value is not having to base
- **Principle**: If you own Fortitude, almost never walk back to heal; it keeps you active on the map farming or fighting. It is strong on nearly every hero and worth more the later you buy it.
- **Reason**: Its regen after not taking damage replaces base trips; it gives HP and out-of-combat healing. The regen is a % of max HP, so it grows with boons and the vitality spike (fineokay).
- **Checkable facts**: Fortitude gives only HP and healing: differs: source says HP + healing only, our page also lists +1.5 m/s move speed (`out/items.md`: 375 HP, 2.25% max-HP regen after 10 s, move speed 1.5m). 375 HP, ~2.2% max HP/s after 10 s, move speed: matches (`out/items.md`, 2.25%). Move speed only above 75% health: not in our pages.
- **Who says it**: some: 2 named creators (0 after 2026-11-26, 1 state a rank) + 1 Reddit commenter (1 thread):
  pot_dl [yt-_vn3iy98W3Q], Reddit user [rd-1y674tb c:19t89djddfsci], fineokay [yt-zY3FIfvOQ2g].
- **Who disagrees**: none found.

### Juggernaut is a buy on almost any hero
- **Principle**: Juggernaut (via Enduring Speed) fits almost any hero.
- **Reason**: It bundles slow resist, melee resist, regen, move speed and a fire-rate cut on enemies who shoot you, so it soft-counters much of the game, and as a T4 it adds health.
- **Checkable facts**: slow resist, melee resist, regen, move speed, fire-rate effect: matches (`out/items.md`). Adds health: differs: source says it adds health as a T4, our page lists Health Regen 15 and no bonus health (`out/items.md`).
- **Who says it**: Reddit only: no named creator + 1 Reddit commenter (1 thread): Reddit user [rd-1y674tb OP].
- **Who disagrees**: Reddit user [rd-1y674tb]: often stops at Enduring Speed rather than going to Juggernaut.

### Fleetfoot is a high-value T2 on most heroes
- **Principle**: Fleetfoot is worth buying on most heroes; Enduring Speed is the easy source of permanent extra move speed.
- **Reason**: No move-speed penalty while shooting, slide distance, weapon damage, bullet resist and a short-cooldown speed burst with slow resist.
- **Checkable facts**: slide distance, weapon damage, bullet resist, speed + slow resist active on 16 s: matches (`out/items.md`). No move penalty while shooting: not in our pages.
- **Who says it**: Reddit only: no named creator + 1 Reddit commenter (1 thread): Reddit user [rd-1y674tb
  c:19t8jbwdkvn0i].
- **Who disagrees**: none found.

### Warp Stone is good on nearly any hero
- **Principle**: Warp Stone suits nearly any hero.
- **Reason**: An escape, or a way to reach a target for an ultimate (Doorman example).
- **Checkable facts**: Warp Stone is a forward teleport (an escape or gap-closer): matches (`out/items.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): Chuckjoe/Joechuck
  [yt-cfkVK0JAH_0].
- **Who disagrees**: none found.

### Cursed Relic and Unstoppable are valid counters against any hero
- **Principle**: Alongside hero-specific picks, Cursed Relic and Unstoppable always work as counters.
- **Reason**: Cursed Relic disables the target outright; Unstoppable makes you immune to crowd control.
- **Checkable facts**: Cursed Relic interrupts, silences, disarms, blocks items: matches (`out/items.md`). Unstoppable immune to stun, silence, sleep, root, disarm: matches (`ontology/mechanics/removal_and_immunity.md`; note it does not block anti-heal).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): Xhitoman [yt--lEyasEsFZg].
- **Who disagrees**: none found.

### Counterspell answers targeted abilities, if you will use it
- **Principle**: Counterspell is the strongest general answer to targeted abilities and has a use in almost every matchup, but skip it until you can remember to parry with it.
- **Reason**: A timed parry negates any ability aimed at you (hooks, Rem's ult, Lash's kit), but it is skill-gated and many players forget they own it.
- **Checkable facts**: next parry blocks enemy abilities and items: matches (`out/items.md`; `ontology/mechanics/removal_and_immunity.md`, which notes which abilities count is not stated).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): Paz [yt-X5KmzW3tbYI].
- **Who disagrees**: none found.

### Knockdown is for heroes who follow up themselves
- **Principle**: Do not treat Knockdown as a general team item; it is best on heroes that can kill the knocked target at once themselves.
- **Reason**: The stun is short, so its value depends on instant follow-up.
- **Checkable facts**: short stun after a delay: matches (`out/items.md`, 0.5 s stun after 2 s).
- **Who says it**: Reddit only: no named creator + 1 Reddit commenter (1 thread): Reddit user [rd-1y9vh6e
  c:19tgn7xftn6e8].
- **Who disagrees**: the parent comment framed Knockdown as a team-wide counter.

### Stamina Mastery if you tend to overpush
- **Principle**: If you overextend often, buy Stamina Mastery as an escape tool.
- **Reason**: Extra stamina lets you dash out when caught.
- **Checkable facts**: +2 stamina: matches (`out/items.md`).
- **Who says it**: Reddit only: no named creator + 1 Reddit commenter (1 thread): Reddit user [rd-1y674tb
  c:19t89bfl8l2yt].
- **Who disagrees**: Reddit user [rd-1y674tb c:19t8a0vwvwnk3]: Magic Carpet instead.

### Tier 1 vitality items are low-regret; higher tiers need a matchup reason (new in Run 5)
- **Principle**: The 800-soul vitality items fit almost any hero and are cost-effective: take their early-mid value and sell them later rather than always upgrading. Tier 2-3 vitality is more niche and tier 4 is easy to get wrong, so think through the matchup first.
- **Reason**: Higher tiers are specialised counters whose value depends on the enemy comp and your role; an upgrade like Lifestrike often costs more than a better counter item would give.
- **Checkable facts**: T1 costs 800: matches (`ontology/mechanics/economy_and_slots.md`). Melee Lifesteal upgrades into Lifestrike: matches (same file).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): fineokay [yt-zY3FIfvOQ2g].
- **Who disagrees**: none found.

### Slow heroes can buy their mobility (new in Run 5)
- **Principle**: A slow, tanky hero with no mobility of its own (Warden) can buy Fleetfoot, or Kinetic Dash for extra stamina, to reach fights and chase.
- **Reason**: The item makes up for low base speed and lets the hero join fights across the map.
- **Checkable facts**: Warden is slow: matches (6.3 m/s, 41st of 45, `ontology/heroes/warden.md`). Kinetic Dash +1 stamina: matches (`out/items.md`).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): Teetwo [yt-VEw--wlarxM].
- **Who disagrees**: none found.

## Counter-buying in general
**How to recognise it**: you are deciding whether to buy an answer to a specific enemy. On the scoreboard: count how many enemies share the threat (damage type, mobility, healing, CC) and whether the threat is fed.

### Prefer counters that hit several enemies; one-hero counters only if cheap
- **Principle**: Buy the catch-all that answers a weakness several enemies share (Slowing Hex vs 3-4 movement heroes, Spirit Resilience vs a spirit team, Inhibitor when one healer keeps five alive). Counter a single enemy only when the item is cheap; for defensive anti-CC, count only reliable, impactful CC.
- **Reason**: An item's value scales with how many enemies share the archetype it answers, so a catch-all is used every fight; a single-hero counter only matters when that hero shows up. "You can't do damage if you're dead" (AShires): buy several defensive items if needed.
- **Checkable facts**: Inhibitor -40% healing: matches (`out/items.md`). Divine Barrier removes all non-stun debuffs: matches (`out/items.md`). Spirit Sap -30 spirit power, -9% spirit resist: matches (`out/items.md`).
- **Who says it**: widely repeated: 4 named creators (0 after 2026-11-26, 2 state a rank) + 1 Reddit commenter (1
  thread): DuckFilms [yt-f4s_56MZ2H8], Midknight [itemize-video], GuyWitaMustache [counter-guywita], AShires
  [ashires-counters], Reddit user [rd-1y9vh6e c:19tgn0fr3jpyc].
- **Who disagrees**: DuckFilms argues against hard-countering one specific hero; the opposite view (one cheap counter can turn a fight) sits in other groups.

### Keep counter-buying small: it is a trade, and play is often the real answer
- **Principle**: Spend about 0-2 items on counters (Midknight: about two, never more than three, supports excepted). Before buying, check your own spikes, whether the enemy actually has answers to you, and whether playing more defensively, levelling an ability earlier, or staying near a teammate who owns the counter does the job. Many heroes (Baba, Solomon) are countered by draft and play, not items.
- **Reason**: A counter makes you stronger against one enemy and weaker against every other (Reddit user); too much counter-buying delays your own spikes (Reddit user, Reddit user); most problems are macro. Timing matters: Metal Skin at 15 min vs a strongly ahead Haze while you need ten minutes of split-push farm pays for itself, at 30 min after your spike it may not (Reddit user). A counter reduces a threat but rarely removes it: there are five other enemies, short-cooldown counters cannot cover everything, and strong heroes have answers to the counters, so do not build fully defensive (October).
- **Checkable facts**: Dispel Magic 45 s cooldown: differs: source says 45 s, our page says 52 s (`out/items.md`). Slowing Hex better than Dispel against Apollo: not in our pages.
- **Who says it**: some: 3 named creators (1 after 2026-11-26, 0 state a rank) + 3 Reddit commenters (2 threads, up
  to 2 from one): Reddit user [rd-1y9vh6e c:19tgc9dx5rtwg], Reddit user [rd-1y9vh6e], Midknight [itemize-video],
  Reddit user [reddit-macro-not-counters], Paz [yt-X5KmzW3tbYI], October [yt-_s2FMTkSHfA].
- **Who disagrees**: counter-video author [counter-video] sets a floor rather than a cap: everyone carries at least one situational survival item on top of the regular build (compatible: floor 1, ceiling 3).

### Match defence to the damage actually coming at you, decided in the match
- **Principle**: Read which way each enemy is building (ability points, first items) and buy the matching defence: spirit defence vs spirit, bullet defence vs gun. Skip bullet resist against heroes whose gun scales poorly (Infernus); buy Metal Skin vs Haze only if she maxes Fixation.
- **Reason**: Defensive souls only pay off against the damage type that is actually hitting you; a mismatched resist is wasted ("a loss of 3200"). What threatens you is only known inside the match (AVG). Counterbuying is reactive: first see what is actually hurting you (e.g. Bebop's bomb), then buy for it (Reddit user [rd-1yfzvob]). Guides leave resist items out of the left-to-right core because they cannot know the enemy comp; buy them for the comp you face (no Spirit Resilience vs an all-gun team, no Metal Skin when their strongest heroes are spirit) or once you start to feel squishy, since an upgrade that does not push you toward winning is an opportunity cost (Reddit users [rd-1xvh603]).
- **Checkable facts**: Metal Skin costs 3,200: matches (`out/items.md`, Vitality T3).
- **Who says it**: some: 2 named creators (0 after 2026-11-26, 1 state a rank) + 5 Reddit commenters (2 threads, up
  to 4 from one): DuckFilms [yt-f4s_56MZ2H8], AVG [yt-wQCYfKbIkW4], Reddit user [rd-1yfzvob c:19ttt3y8kojpd],
  Reddit user [rd-1xvh603 c:19sl6x9ma1ktd], Reddit user [rd-1xvh603 c:19sl6ws101axw], Reddit user [rd-1xvh603
  c:19sl73qks4y3n], Reddit user [rd-1xvh603 c:19sl92hkcofqb].
- **Who disagrees**: none found.

### Learn a short list of go-to counters (new in Run 5)
- **Principle**: Keep a few defensive answers ready and know what each is for: Slowing Hex vs mobility, Dispel Magic vs DoTs and enemy offensive items, Counterspell vs big ults, Metal Skin vs gun burst (e.g. Haze ult), Healbane vs heavy heals, Warp Stone if you must escape often. Ask from game start who you die to, who escapes, and who their biggest threat is.
- **Reason**: One counter at about 3.2k can decide whether you die, and counter-buying is how you come back from a soul deficit and shut down a fed carry (Nightlyy); single items can turn a game, so you need to know the shop to react when someone snowballs (lukas); most counterbuys come down to Hex, Dispel and Metal Skin (Reddit user: ~90%).
- **Checkable facts**: typical counter ~3.2k: matches (T3 = 3,200, `ontology/mechanics/economy_and_slots.md`). "~90% of counterbuys": not in our pages.
- **Who says it**: some: 2 named creators (1 after 2026-11-26, 0 state a rank) + 2 Reddit commenters (1 thread):
  Nightlyy [yt-m2AAaMPxBAA], lukas [yt-MRKAc138ry8], Reddit user [rd-1yfzvob c:19ttifitzq405], Reddit user
  [rd-1yfzvob c:19ttj075vqklc] (bare: learn items and categories for counterbuying).
- **Who disagrees**: none found (October, under "Keep counter-buying small", warns a counter reduces a threat rather than removing it).

### Resist items are worth less on low-HP evasive heroes (new in Run 5)
- **Principle**: State: your hero has very low base HP and growth (Mina, Pocket, Paige) or plays at the back. Resist items give little; avoid fair fights and buy mobility, stamina and Dispel Magic instead. Resists and defence matter more the closer to the enemy you play.
- **Reason**: Resist multiplies a small HP pool (doubling 1 HP is 2 HP); such heroes win by dodging (Dispel removes slowing hexes) (Reddit users [rd-1xvh603]). Low HP makes resist items less effective and leaves no margin for committal melees (purplebunz).
- **Checkable facts**: Mina lowest-HP hero: matches (630 HP, 45th of 45, `ontology/heroes/mina.md`). Resist value scales with HP: matches (EHP = HP / (1 − resist), `ontology/mechanics/formulas.md` §3.4).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank) + 3 Reddit commenters (1
  thread): Reddit user [rd-1xvh603 c:19sl6xqpriw0w], Reddit user [rd-1xvh603 c:19sl72tahcihv], Reddit user
  [rd-1xvh603 c:19sl8dh2nftep], purplebunz [yt-ww1W4N6_tsU]. (Two more comments in the thread, c:19sl6yw6hlgv9 and
  c:19sl6zme7qftu, agree; users not identified, not counted.)
- **Who disagrees**: none found.

### Sort counters into hard and soft denial
- **Principle**: Hard denial stops a threat completely (cleanse, immunity); soft denial weakens it (resist, fire rate cut). Soft is usually the offensive pick, hard the defensive one (exceptions: Unstoppable, Indomitable, Divine Barrier, Dispel).
- **Reason**: Soft denial lets you trade harder through a threat; hard denial removes it for a window.
- **Checkable facts**: Rusted Barrel -32% fire rate: matches (`out/items.md`). Suppressor -28% fire rate on spirit damage: matches (`out/items.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 1 state a rank): GuyWitaMustache
  [counter-guywita].
- **Who disagrees**: none found.

### If nobody has bought your counter, play greedy (enemy has no counter item)
- **Principle**: State: the enemy has not bought the item that answers your hero. Build greedily and bully side laners; once a counter threat shows (a Vindicta, a Slowing Hex), stop pushing deep for waves that will come to your Walker anyway.
- **Reason**: Without the counter your strength is unanswered, and repeated bullying teaches the laner not to walk up alone; with the threat present an unneeded push is just risk.
- **Checkable facts**: none.
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 1 state a rank): Nik Krajnc (coach)
  [yt-u_Sieyq31sQ].
- **Who disagrees**: none found.

## How stats stack
**How to recognise it**: you already own (or the enemy already has) some of the stat you are about to add. Stacking rules are mechanics; the sources' rules below are checked against our pages, several of which mark the formula as untested.

### Resists and shred stack with diminishing returns; additive stats do not
- **Principle**: Expect less than the sum when stacking resist items, and enemy shred items also combine to less than their sum. Fire rate, weapon damage, spirit power and health keep adding linearly.
- **Reason**: Resists, shred, % damage penalties and amps multiply the damage that is left rather than adding percentages (ten 10% items give 65.1%, not 100%; Spirit Resilience + Enchanter's Emblem give 43%, not 48%, Nightlyy). Effective health still rises steeply with resist (90% resist is like 10× health).
- **Checkable facts**: resists multiply (1 − 0.9^10 = 65.1%; 40% + 20% = 52%): matches the assumed model, untested (`ontology/mechanics/formulas.md` §3.2, test S2). Shreds 25% + 20% combine to 40%: not in our pages (shred model unknown, `ontology/mechanics/formulas.md` §3.3). 52% resist minus 40% shred leaves 12%: not in our pages (one of the untested options, §3.3). Fire rate and weapon damage additive: matches the assumed model, untested (`ontology/mechanics/formulas.md` §1.2, §1.4). Spirit power additive: matches (`ontology/mechanics/formulas.md` §2.1). Damage amps and penalties diminish: matches (`ontology/mechanics/damage_and_stacking.md`, 2026-11-26). 90% resist ≈ 10× health: matches (EHP = HP / (1 − resist), `ontology/mechanics/formulas.md` §3.4). Spirit Resilience 30% + Enchanter's Emblem 18% = 43%: matches the multiplicative model (1 − 0.7 × 0.82 = 42.6%; `out/items.md`, `ontology/mechanics/formulas.md` §3.2, untested).
- **Who says it**: some: 3 named creators (3 after 2026-11-26, 1 state a rank): Midknight [yt-3vrr5wzCAbQ],
  WhichWireDL [yt-7LJTu0xNcIw], Nightlyy [yt-m2AAaMPxBAA].
- **Who disagrees**: none found (WhichWireDL argues against adding resist percentages linearly).

### Value % damage amps and % damage suppression highly
- **Principle**: % damage amplification (Rebuttal's parry amp) and % damage suppression (Inhibitor, Silencer) gain value as both sides buy more items.
- **Reason**: They multiply total damage instead of adding to base; four +20% weapon items give 180%, and a 30% amp on top gives 234%, not 210%. One item cutting an enemy's damage ~30% is like deleting 30% of their souls.
- **Checkable facts**: Inhibitor -30% damage: matches (`out/items.md`). Silencer -25% outgoing spirit damage: matches (`out/items.md`). Amp multiplies on top of weapon damage % (234% example): not in our pages (`ontology/mechanics/damage_and_stacking.md` only says amps diminish with each other).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 1 state a rank): Midknight [yt--KOAn9KF2ls].
- **Who disagrees**: none found.

### Flat bonus damage on a self-healing ability is healed back
- **Principle**: State: your hero has a damaging ability that heals for a share of its damage. Prioritise flat proc items (Mystic Burst, Quicksilver Reload) early and land on-hit procs like Tankbuster with that ability.
- **Reason**: The added flat damage is also healed, roughly doubling both damage and healing; Tankbuster procs on every hero an area ability hits, so a multi-hit heals a lot.
- **Checkable facts**: Flog heals ~40% of its damage: matches (`out/heroes/lash.md`, heal vs heroes 40%). Mystic Expansion costs 800: matches (`out/items.md`, Spirit T1). Tankbuster procs once per hero hit: not in our pages. 1,300 healing from one Flog on four targets (sandbox): not in our pages.
- **Who says it**: some: 2 named creators (2 after 2026-11-26, 2 state a rank): Deathy [yt-6QUckxgfuzw], Midknight
  [yt-3vrr5wzCAbQ].
- **Who disagrees**: none found.

### Team-wide shred vs a self-only amp
- **Principle**: Know whether a debuff item helps the team or only you: Bullet Resist Shredder and Mystic Vulnerability lower the target's resist for everyone; Escalating Exposure amplifies only your own damage.
- **Reason**: Team-wide shred multiplies all team damage on the target; a self-only amp does not.
- **Checkable facts**: Escalating Exposure amps "your Spirit Damage to the target": matches (`out/items.md`). Shredder and Mystic Vulnerability reduce the target's resist: matches (`out/items.md`).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): WhichWireDL
  [yt-7LJTu0xNcIw].
- **Who disagrees**: none found.

### Pair healing items with resistances
- **Principle**: When stacking healing, add resists too.
- **Reason**: The more resist you have, the more each healed HP is worth, since every HP takes more raw damage to remove.
- **Checkable facts**: consistent with the effective-health definition HP / (1 − resist): matches (`ontology/mechanics/formulas.md` §3.4).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): SpookiShow
  [yt-Mb5HddaRRxU].
- **Who disagrees**: none found.

### Chained crowd control gets shorter
- **Principle**: Follow-up CC on a target that was just CC'd is shortened; if your kill setup needs a second CC to land in full, buy Duration Extender or Superior Duration.
- **Reason**: A target hit by several CCs gains rising debuff resist, so chained CC lasts less and the target can parry or escape sooner.
- **Checkable facts**: chained CC grants scaling resist: matches (`ontology/mechanics/damage_and_stacking.md`, -15% per CC within 9 s, max -35%).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): Dreamer [yt-QpUUlNRkZMM].
- **Who disagrees**: none found.

### Fire-rate slows overlap poorly
- **Principle**: Do not count on stacking fire-rate slows; an extra fire-rate debuff item (Juggernaut) is worth less if your kit already provides one.
- **Reason**: Fire-rate reduction on a target is capped (source: 50%), so overlapping sources are partly wasted.
- **Checkable facts**: fire-rate slows stack with diminishing returns: matches (`ontology/mechanics/damage_and_stacking.md`, 2024-09-26). A hard 50% cap: not in our pages.
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): fatc_dl [yt-vN2POqkv0fk].
- **Who disagrees**: none found.

### Do not double up on the same aura
- **Principle**: If a teammate has (or will core) Hunter's Aura or Heroic Aura, do not buy a second copy.
- **Reason**: These auras do not stack.
- **Checkable facts**: same aura does not stack: not in our pages.
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 1 state a rank): Midknight [yt-3vrr5wzCAbQ].
- **Who disagrees**: none found.

### Spirit power and boon-scaling stats stay useful late
- **Principle**: Raw spirit power is not "flat damage" that falls off; prefer items whose numbers scale with boons or your damage stats (the tooltip icon shows which).
- **Reason**: Spirit power boosts every ability and every spirit-scaling item you own or will buy; boon-scaling items keep growing with your level.
- **Checkable facts**: +10 SP on a 0.9× ability = +9 damage: matches (`ontology/mechanics/formulas.md` §2.2). Spirit Shielding 300 + 5/boon (350 at 10 boons): matches (`out/items.md`). Boon cap 35: matches (35 boons, `ontology/mechanics/economy_and_slots.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): Midknight [itemize-video].
- **Who disagrees**: none found.

### Few items actually trigger on melee
- **Principle**: Melee builds converge on one core (named: Melee Charge, Lifestrike, Point Blank, Hunter's Aura, Colossus, Spirit Strike, early Bullet Resist Shredder); among T1-T2 only Spirit Strike and Bullet Resist Shredder help melee.
- **Reason**: Only six items trigger on melee hits (three of them upgrade into the other three); weapon-damage or resist items help melee only as a side effect.
- **Checkable facts**: Melee Lifesteal → Lifestrike, Spirit Strike → Spirit Snatch, Melee Charge → Crushing Fists: matches (`ontology/mechanics/economy_and_slots.md`).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 1 state a rank): Melee Infernus
  [yt-GIRquG8svd8].
- **Who disagrees**: none found.

## Selling, slots and the shop
**How to recognise it**: slots full (9 base, up to 12 after enemy Walkers fall), or you are about to walk to a shop. Sources give no soul threshold for selling.

### When slots fill, sell what has the least value left
- **Principle**: Sell a weak utility item (a small shield item) or an early tempo item (Fury Trance) to make room, not the item that scales your whole kit (a radius item).
- **Reason**: Tempo items were bought for an early spike and are meant to be sold (Reddit user); a radius item keeps multiplying your abilities (pot_dl).
- **Checkable facts**: sell-back returns 50%: matches (`ontology/mechanics/economy_and_slots.md`).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank) + 1 Reddit commenter (1
  thread): pot_dl [yt-J_4lqe2WleQ], Reddit user [rd-1yhc3om c:19txk4q611jkx].
- **Who disagrees**: none found.

### Do not walk to base to shop; base only when low
- **Principle**: Buy at a lane or secret shop instead of walking to base; go back only below about 50% HP or when you need a full reset. Farm front to back along your route.
- **Reason**: A base trip wastes ~20 s of farm or fight and leaves teammates alone; above half HP you can heal from grapes or minions.
- **Checkable facts**: "50% HP rule" and "~20 s wasted": not in our pages. Neutral/secret shop exists on the map: matches (`ontology/mechanics/macro.md`).
- **Who says it**: some: 2 named creators (1 after 2026-11-26, 2 state a rank): pot_dl [yt-_vn3iy98W3Q], Nik Krajnc
  (coach) [yt-u_Sieyq31sQ].
- **Who disagrees**: none found.

### Leave the shop zone right after buying cooldown reduction
- **Principle**: Buy, then leave the shop area at once.
- **Reason**: Cooldown reduction from a new item only starts applying once you leave the shop/refund area.
- **Checkable facts**: CDR starts on leaving the shop zone: not in our pages (`ontology/mechanics/macro.md` lists `citadel_shop_reset_time` 10 with unknown meaning).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): Dreamer [yt-yEIh0cOCwYI].
- **Who disagrees**: none found.

## General play: fights, spikes and tempo
**How to recognise it**: any fight or the moment before one. Scoreboard cues: who just bought an item or levelled (spikes), which enemy ultimates/items are up, how many players each side has alive.

### Play spike to spike
- **Principle**: When you hit a power spike (ability point, item, 4.8K threshold) it is "your turn": use it at once (fight, take tower damage, steal camps), then farm the next one; between spikes respect the enemy's turn. Learn your own spikes first, then other heroes'. Gun carries whose first spike is a T4 stay in side lanes and fight less early.
- **Reason**: A spike is worth most the moment you get it and fades as others reach theirs; spike plus correct execution is what creates and recovers leads. Windows differ per matchup (strong-early heroes have long gaps later; Wraith and Lady Geist peak at their tier-2 ability). Off a spike, your job is to reach the next one fast, not to force fights: some heroes' fight-winning power is one ability (Dynamo's ult), so a fight without your tools is lost however rich you are (Daniway).
- **Checkable facts**: 4.8K spirit investment is a spike: matches (`ontology/mechanics/economy_and_slots.md`). Tier-2 ability spike ~2,600 souls: not in our pages (2,600 is an ability-point threshold, `ontology/mechanics/economy_and_slots.md`, but "tier-2 ability" timing is not stated). Shiv's knife-max point 200-300 souls away: not in our pages.
- **Who says it**: widely repeated: 4 named creators (2 after 2026-11-26, 3 state a rank) + 1 Reddit commenter (1
  thread): AVG [yt-wQCYfKbIkW4], ftFades [yt-SntfDJYhb5Y], Reddit user [rd-1yc1mxr c:19tm3osw1k938], BasimZB
  [yt-1pnA523Or_w] (bare), Daniway [yt-o6LRaHE_ZUI].
- **Who disagrees**: none found (ftFades calls tempo the biggest skill gap in the game).

### Keep stamina and damage cooldowns in reserve until the fight
- **Principle**: Do not spend your movement ability or your stamina to enter a fight, keep at least two stamina (one dash-jump) when engaging and never drop below one while crossing the map; get height with wall jumps, bounces and ziplines. Likewise do not burn damage cooldowns on waves or camps when a fight may start; shove with gun and melee. Only very fed, with every enemy accounted for, commit everything on an isolated target.
- **Reason**: Stamina and cooldowns left when a fight starts decide both your damage and whether you can escape; lurking enemies punish an empty bar (MikeSwift, AShires); spent abilities leave you weak if the fight starts (Dreamer).
- **Checkable facts**: none (the stamina numbers are AShires' personal rules).
- **Who says it**: widely repeated: 4 named creators (1 after 2026-11-26, 3 state a rank): AShires
  [yt-tqdUnJ0W9s4], MikeSwift [yt--k9wju_Q_pA], HERESY [think-eternus-heresy] (bare: wall jumps), Dreamer
  [yt-yEIh0cOCwYI].
- **Who disagrees**: none found.

### Punish the window after a key cooldown
- **Principle**: Bait out the enemy's signature trade/escape/defence cooldown, then commit everything while it is down; while it is up, keep distance and do not take the trade. Identify the one cooldown that matters per hero.
- **Reason**: These abilities have long cooldowns, so once spent the hero has no escape or trade tool and is easy to punish; many newer heroes are countered this way rather than by items (Paz).
- **Checkable facts**: Paige Plot Armor 28 s, Rem Tag Along 40 s, Sinclair Spectral Assistant 40 s, Ivy Stone Form 40 s, Wraith teleport 50 s with -32 s at T3, Abrams Shoulder Charge 33 s, Calico bombs 14 s: matches (`out/heroes/paige.md`, `rem.md`, `sinclair.md`, `ivy.md`, `wraith.md`, `abrams.md`, `calico.md`). Venator shotgun miss gives 23 s: differs: source says 23 s, our page says Gutshot cooldown 20 s (`out/heroes/venator.md`).
- **Who says it**: some: 2 named creators (1 after 2026-11-26, 0 state a rank): DuckFilms [yt-f4s_56MZ2H8], Paz
  [yt-X5KmzW3tbYI].
- **Who disagrees**: none found.

### Play the fight to your hero's role
- **Principle**: A squishy damage hero without its escape or cleanse waits on the edge and picks the killable backliner instead of diving the tank or an active silence zone; backliners do not commit deep while enemy cooldowns are up, letting the frontline soak them, and switch targets the moment one escapes. Engage heroes commit their engage.
- **Reason**: Going in without escape on a squishy hero means instant death; going deep early splits the fight and you take every enemy ability alone. A slow, heavy hero (Victor) against a mobile one (Vindicta with Flight) should not hard commit without its key tool and should fall back to the Guardian instead, since a failed commit lets the kiting enemy kill it (FiveKWatts).
- **Checkable facts**: Victor is slow: matches (6.3 m/s, 41st of 45, `ontology/heroes/victor.md`). Heroes bucketed by weight and stamina recovery, Victor weight tier 3: not in our pages.
- **Who says it**: some: 3 named creators (1 after 2026-11-26, 2 state a rank): AVG [yt-wQCYfKbIkW4], Nik Krajnc
  (coach) [yt-u_Sieyq31sQ], FiveKWatts [yt-SaWE1oSOQwE].
- **Who disagrees**: none found.

### Commit together to a weak plan rather than half the team
- **Principle**: When the team is split on going in, commit together even to a bad call.
- **Reason**: Hesitation means dying one by one (Danscara lost a fight while holding three Rejuvenator credits).
- **Checkable facts**: Rejuvenator gives instant-revive credits (one per ally, so three credits is possible): matches (`ontology/mechanics/macro.md`).
- **Who says it**: some: 2 named creators (0 after 2026-11-26, 1 state a rank): HERESY [think-eternus-heresy],
  Danscara [farm-danscara].
- **Who disagrees**: 3 Reddit users [rd-1yc8mwg] (Run 5): do not follow a teammate's bad chase to rescue them; each player who joins pulls in the next until everyone dies (see "Do not follow a bad chase"). Deathy [yt-6d-6FmQcKvI] prefers a half-commit at the edge of an unclear fight (see "Play unclear fights conditionally").

### Do not follow a bad chase (new in Run 5)
- **Principle**: When one teammate chases or engages badly, do not follow to rescue them; a bad fight stays bad however fed you are. Suspect that a lone side-pusher may not be alone before jumping them.
- **Reason**: Each extra player who joins pulls in the next, a cascade until everyone dies; being ahead in souls does not save you.
- **Checkable facts**: none.
- **Who says it**: Reddit only: no named creator + 3 Reddit commenters (1 thread): Reddit user [rd-1yc8mwg
  c:19tl6x6dmf02q], Reddit user [rd-1yc8mwg c:19tl8zbn4rsbk], Reddit user [rd-1yc8mwg c:19tl73ue3xp2c].
- **Who disagrees**: HERESY, Danscara: commit together even to a bad call rather than dying one by one (see "Commit together to a weak plan").

### Souls are not strength: compare items and key cooldowns before a fight (new in Run 5)
- **Principle**: Before engaging, read power, not just the souls column: your carry's items, whether the enemy's main answer (a lockdown ult, McGinnis' turrets) is down, and whose resists and shred line up. Two heroes at equal souls can be far apart.
- **Reason**: An isolated target with no bullet resist loses to a gun hero stacking shred (Hunter's Aura plus a resist shredder) at equal souls (Nightlyy); a fight without your tools is lost however rich you are (Daniway); an engage is safe only when the enemy's punishing tool is down and your damage is high enough, and without a clear read every player plays safe and nobody starts the Mid Boss (GlutenSnake).
- **Checkable facts**: none numeric (examples as stated: Wraith at 30K souls vs no Lash ult means go in).
- **Who says it**: some: 3 named creators (1 after 2026-11-26, 2 state a rank): Nightlyy [yt-m2AAaMPxBAA], Daniway
  [yt-o6LRaHE_ZUI], GlutenSnake [yt-30lXEC9NgJ8] (commentary on an ability-draft match).
- **Who disagrees**: none found.

### Do not be a passenger (new in Run 5)
- **Principle**: When it is not your turn, deny and keep your HP up so that you are the one ready to press when the enemy slips, rather than waiting for a kill you have no hand in.
- **Reason**: A passenger has no control over the outcome; preparing during the enemy's turn lets you start the pressure earlier.
- **Checkable facts**: none.
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): Deathy (coach)
  [yt-6d-6FmQcKvI].
- **Who disagrees**: none found.

### Play unclear fights conditionally (new in Run 5)
- **Principle**: In a fight you are unsure of, do not spend all your stamina going in or run at once: stay at the edge, trade some HP, turn on them if they chase, then commit or leave once the fight shows its shape. Lingering half-in at a Guardian fight is the worst option.
- **Reason**: All-in with no stamina leaves no way out; a middle option lets you read the fight before risking everything; one player overextending late can sink the team.
- **Checkable facts**: none.
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): Deathy (coach)
  [yt-6d-6FmQcKvI].
- **Who disagrees**: partly HERESY, Danscara ("Commit together to a weak plan"): hesitation means dying one by one.

### Finish low targets; from mid game do not trade 1-for-1 (new in Run 5)
- **Principle**: Focus the low-HP enemy to finish them; from the mid game avoid 1-for-1 deaths and die only if it buys two or three kills.
- **Reason**: A dead enemy cannot base and come back to the fight; when you die in the mid game the outcome is left to your teammates.
- **Checkable facts**: none.
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 1 state a rank): Tangerine [yt-QyTYqL7dbdI].
- **Who disagrees**: none found.

### Do not hoard a team-fight ult (new in Run 5)
- **Principle**: Do not wait for a five-man wipe; finishing one enemy or forcing the team off an objective is enough use.
- **Reason**: An ult never used costs more than one used imperfectly.
- **Checkable facts**: none.
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): Humble Pendant
  [yt-7O_6-WAqi88].
- **Who disagrees**: none found.

### Down players: stop fighting, even when ahead (players dead)
- **Principle**: State: your team is down numbers (e.g. 4v6), even if ahead in souls. Stop fighting; give up an objective or even a Walker rather than take a 5v6 under their Walker or trickle in.
- **Reason**: Fights are a numbers game; even a favourable trade puts your richer players on long timers, stops their farming and lets the enemy take jungle and recover.
- **Checkable facts**: richer players respawn later: matches (`ontology/mechanics/macro.md`, +6 → +22 s).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): DuckFilms [yt-gwEul-FAWUk].
- **Who disagrees**: none found.

### Take secure solo kills when the other enemies are visible
- **Principle**: Take 1v1s you can win when the rest of the enemy team shows far away on the map; prefer 1v1s against gun carries if your kit cripples fire rate.
- **Reason**: A solo kill pays more of the bounty to you alone than a shared kill; seeing the others makes it safe.
- **Checkable facts**: solo kill pays 125% of the bounty: matches (`ontology/mechanics/macro.md`). "Shared kill pays 100%": differs: source says 100% split between two, our page says 115% team total for two participants (`ontology/mechanics/macro.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): fatc_dl [yt-vN2POqkv0fk].
- **Who disagrees**: none found.

### Check the scoreboard for enemy items before committing your ultimate
- **Principle**: State: your ultimate is ready. Look at enemy items (Tab) before using it.
- **Reason**: An unseen curse-type item cancelled his ult and left him useless in the fight.
- **Checkable facts**: Cursed Relic interrupts: matches (`ontology/mechanics/channels_and_interrupts.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 1 state a rank): AShires [yt-tqdUnJ0W9s4].
- **Who disagrees**: none found.

### Break line of sight against tethers, drains and charged shots
- **Principle**: Play around cover and break line of sight when a tether/drain/chain is on you or a charged shot is ready.
- **Reason**: Breaking line of sight ends the effect (Bill's ult chains, Lady Geist's drain, Lash's heal-back, Violet's stun) and denies charged-shot procs (Grey Talon waits for an open line).
- **Checkable facts**: which effects break on line of sight: not in our pages.
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): DuckFilms [yt-f4s_56MZ2H8].
- **Who disagrees**: none found.

### This patch rewards early and mid-game tempo (clock: lane and first rift)
- **Principle**: State: current patch (December 2026). Draft heroes with strong early/mid flat-damage spikes, win lane, play the first rift.
- **Reason**: Lane control pays more, heroes have less HP and more gun growth so it is easier to die in lane, solo side objectives pay more, and comeback mechanics were cut, so falling behind is harder to recover.
- **Checkable facts**: solo Walker 1,838 souls: matches (`ontology/mechanics/macro.md`, 1,837.5). 80% of comeback souls of a player 20% above average go to the two poorest: matches (`ontology/mechanics/macro.md`). Paradox base HP 695: matches (`out/heroes/paradox.md`). First kill per player +50: not in our pages (only the total, +175, `ontology/mechanics/macro.md`). Trooper +10% damage to heroes, +4% base gun, +5% bullet growth per boon: not in our pages.
- **Who says it**: single source: 1 named creator (1 after 2026-11-30, 0 state a rank): POSHYPOP [yt-kpXw-CsLp2o].
- **Who disagrees**: none found.

## General play: farming and economy
**How to recognise it**: no fight on, or between fights. Scoreboard cues: your souls vs the lobby, which lanes are free, clock (sinners from 8:00, Urn from 10:00).

### Keep farming between fights; souls and objectives beat KDA
- **Principle**: After lane, make as many souls as you can while still showing up to the important fights; everyone farms between fights, whatever the role; balance farming and fighting at your hero's point (Wraith toward farm, Drifter and Vindicta toward fight). A 10/0 player who does not farm or take objectives can lose.
- **Reason**: Souls are your agency, the main resource; falling too far behind means you cannot fight or contest; objectives do not respawn but enemies do. Farming heroes win through items, fighting heroes by turning strength into the enemy's lost farm. Only farming leaves your team a player short, only fighting leaves you behind and a bag of souls for the enemy, so after a spike do one impactful thing, then farm to the next (Daniway). Waste no movement (hit a box while backing); small gains add up (MikeSwift). It is an objective game, not a kills game: enemies who chase kills instead of denying, boxing or guarding camps signal an easy game (Reddit users [rd-1yjaus6]).
- **Checkable facts**: none numeric.
- **Who says it**: widely repeated: 4 named creators (1 after 2026-11-26, 3 state a rank) + 6 Reddit commenters (3
  threads, up to 3 from one): Eskay [yt-mOyPbucB8NI], Reddit user [rd-1yazqwb c:19tonalcrjbk5], Reddit user and
  Reddit user [rd-1ybvb01], AVG [fight-or-farm-avg], Daniway [yt-o6LRaHE_ZUI], MikeSwift [yt-iWpbaSo3Ilw], Reddit
  user [rd-1yjaus6 c:19u0wg3oxtgg3], Reddit user [rd-1yjaus6 c:19u0w0z7zc328], Reddit user [rd-1yjaus6
  c:19u0w1r4d9abk].
- **Who disagrees**: none found (AVG warns not to over-generalise the farm/fight split).

### Waves first; jungle fills the gaps
- **Principle**: Farm priority: lane waves, then sinner's sacrifices, then jungle camps, then boxes. Farm side lanes when free and use jungle only while lanes are busy or pushed; leads come from pushing waves and fighting between them, not sitting in your jungle. Watch the minimap so a far trip does not cost you a wave. Late, a high-damage carry takes nearby camps before sinners; a team-fight hero stays with the team.
- **Reason**: Troopers pay more than boxes and jungle, and a missed wave also hits your Guardian/Walker; sinners take the same time at 8 or 30 min while camp clear speed grows with your damage; pure jungling only works where opponents do not punish (around mid game a kill is worth about 1,000 souls). Trooper souls not taken vanish for good, while camp and bag souls stay on the map for someone to collect (Shotty). Kills are a bonus, not the main income: one wave of last hits and denies can be worth a kill with no risk, so never chase one kill while several waves die alone (B3C).
- **Checkable facts**: kill worth ~1,000 souls mid game: matches at ~16:00 (base 200 + 50/min, `ontology/mechanics/macro.md`). Sinner's Sacrifice from 8:00, value grows +1.5%/min: matches (`ontology/mechanics/macro.md`). Waves pay most: not in our pages as a comparison. Kill worth ~175 plus game-time scaling: differs: source says ~175 base, our page says base 200 at 0:00 rising to 2,200 at 40:00, with +175 only as the first-kill bonus (`ontology/mechanics/macro.md`). Extra kill souls when your team is behind: not in our pages as a bounty rule.
- **Who says it**: widely repeated: 5 named creators (1 after 2026-11-26, 0 state a rank) + 1 Reddit commenter (1
  thread): Reddit user [rd-1y61u5z c:19t7zgdnonght], Rgpenguin [yt-Cw9C_NjaWPE], Metro Deadlock [yt-sY0iicBlgcs],
  fineokay [yt-rFwmwQkhpl8], Shotty [yt-NNbrCxDiS4o], B3C [yt-7Q5GSaFP0Wo].
- **Who disagrees**: none found.

### Clump camp creeps and parry them
- **Principle**: Pull camps from range or with line of sight so creeps bunch up, then hit them all at once with AoE or melee; parry the clump and re-parry on cooldown (not with Rebuttal). With Cultist Sacrifice, consume the lone big creep of a mixed camp.
- **Reason**: More creeps per hit clears faster; parried creeps take bonus damage; seconds saved per camp add up.
- **Checkable facts**: parried creeps take bonus damage: not in our pages (`ontology/mechanics/damage_and_stacking.md` notes a 30% parry bonus without saying if it applies to creeps).
- **Who says it**: widely repeated: 4 named creators (0 after 2026-11-26, 2 state a rank): Metro Deadlock
  [yt-sY0iicBlgcs], AShires [ashires-macro], HERESY [think-eternus-heresy], Paz [lane-guide-paz].
- **Who disagrees**: Metro Deadlock argues against using Cultist Sacrifice on one of three equal creeps.

### Souls belong on the hero who scales with them
- **Principle**: Let carries pick up soul bags (otherwise a tank/support, not a less reliable utility player); the two side laners absorb most souls. If the planned carry keeps dying, take the side lane yourself and switch to damage items.
- **Reason**: Souls are worth most on the hero who scales with them; a utility build cannot carry. Think of farm priority as positions 1-6: souls poured into a hero with weak late damage are wasted next to a true carry, a hero that needs items cannot be position 6, and an item-hungry hero needed in mid-game fights sits at 2-3 as off-carry or frontliner (Vezdav).
- **Checkable facts**: none.
- **Who says it**: some: 3 named creators (2 after 2026-11-26, 1 state a rank) + 1 Reddit commenter (1 thread):
  Rgpenguin [yt-Cw9C_NjaWPE], Paz [yt-2nnVJR_gCqM], Reddit user [rd-1yazqwb], Vezdav [yt-10KR0H9Ef8g].
- **Who disagrees**: none found.

### Rank income by value per time; farming is a choice, not autopilot (new in Run 5)
- **Principle**: Keep a mental price list and take the option that pays most for the time. Rough mid-game order (Deathy): Urn about equal to a solo kill, then a solo Walker, then mid boxes, then the rest; camps rank lower but still beat a kill split five ways. Solo kills and solo Walkers are "flash farming" moments that make you ~4k richer at once; farm so you can create them. While farming, keep checking map, cooldowns, HP and items for something worth more.
- **Reason**: Everyone can farm camps; the rich players got their souls from high-value events, so AFK camp farming is not the most efficient income (Deathy, who calls this one of the most farm-heavy metas yet and the order rough). Strong players re-make the farm decision continuously against the state (POSHYPOP).
- **Checkable facts**: Guardian ~1,400: matches (1,375 total, `ontology/mechanics/macro.md`). First Urn ~1,000: matches (950 at 10:00 plus a 35% runner bonus, `ontology/mechanics/macro.md`). Solo Walker ~2,000: differs: source says ~2,000, our page says 1,837.5 to the solo player (`ontology/mechanics/macro.md`). Tier-2 camp 300-400; mid boxes worth ~1.5 Sinner's Sacrifices, up at 10:00, respawn every 3 min: not in our pages.
- **Who says it**: some: 2 named creators (2 after 2026-11-26, 0 state a rank): Deathy (coach) [yt-6d-6FmQcKvI],
  POSHYPOP [yt-kthi1t_pR28].
- **Who disagrees**: none found (both argue against "farm safely and carry late" by AFK camping).

### Shoot every orb you last hit and deny theirs (new in Run 5)
- **Principle**: Shoot the soul orb of every trooper you last hit and deny enemy orbs, especially after 8 minutes.
- **Reason**: Before 8 min a last hit pays 65% at once and 35% as an orb; after 8 min the last hit pays nothing up front and the whole value is in the orb, so unshot orbs feed the enemy.
- **Checkable facts**: 65/35 split, then 100% in the orb after 8:00: differs: our page says half the bounty flies up as a deniable orb and the other half drops as a ground orb, with the same 0.5 ratio in laning and post-laning (`ontology/mechanics/macro.md`). Denier gets 100% of the orb: matches (`ontology/mechanics/macro.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): B3C [yt-7Q5GSaFP0Wo].
- **Who disagrees**: none found.

### Only a few things are fixed; learn why a play works (new in Run 5)
- **Principle**: Fixed points: Sinner's Sacrifices at 8 minutes, play around the Mid Boss whenever it is contestable (after about 18 minutes), and boxes matter. Everything else depends on matchup, hero, souls and items.
- **Reason**: "Do X at time Y" rules work at low ranks but fail from Ascendant up, where you must adapt to the state.
- **Checkable facts**: Sinner's Sacrifice from 8:00: matches (`ontology/mechanics/macro.md`). Mid Boss contestable after ~18 min: not in our pages (it is alive from 0:00, `ontology/mechanics/macro.md`; "contestable" is a judgement).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): POSHYPOP [yt-kthi1t_pR28].
- **Who disagrees**: none found.

### Pick farm routes where resources sit close together
- **Principle**: Route through clustered resources (the triple sinners by the tower, a four-camp loop) and minimise walking.
- **Reason**: Travel is a large share of clear time; seconds per camp add up to thousands of souls a game.
- **Checkable facts**: none.
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): Metro Deadlock
  [yt-sY0iicBlgcs].
- **Who disagrees**: none found.

### Crates matter more later in the game (clock: late mid game on)
- **Principle**: State: clock. Crates matter less in lane and more later; heavy crates especially in late mid and late game.
- **Reason**: Crate souls at spawn were cut and moved into per-minute growth.
- **Checkable facts**: crate souls grow per minute: matches (`ontology/mechanics/macro.md`, small 18 + 2/min, heavy 36 + 4/min). Sinner's Sacrifice 80 + 1% max HP per hit: not in our pages.
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): HERESY [yt-l5wKOegakd4].
- **Who disagrees**: none found.

## General play: map, vision and team
**How to recognise it**: any time. These are habits, not reactions to a scoreboard number.

### Call what you see and say the plan
- **Principle**: Call missing enemies, enemy ults used, urn and buff spawns, pivotal objectives (mid boss, sieges) and the plan; ask whether a teammate needs to buy before starting a fight and say where you will farm.
- **Reason**: At least one teammate will have forgotten (HERESY says a worse draft was won only through calls); you do not want to fight while a teammate holds unspent souls (Dreamer). Commit to your own play and say it ("I am farming jungle, don't push"): two players often bait each other forward into a play neither wants, and a clear call breaks the loop (Deathy).
- **Checkable facts**: none.
- **Who says it**: widely repeated: 5 named creators (1 after 2026-11-26, 2 state a rank) + 1 Reddit commenter (1
  thread): HERESY [think-eternus-heresy], Paz [lane-guide-paz], Reddit user [reddit-macro-not-counters
  c:19trln1bncd0g], AVG [yt-wQCYfKbIkW4] (bare), Dreamer [yt-yEIh0cOCwYI], Deathy (coach) [yt-6d-6FmQcKvI].
- **Who disagrees**: none found.

### What reveals you on the minimap
- **Principle**: To stay hidden for an ambush, do not shoot minions and avoid being hit by them. Weapon damage to heroes also reveals you; a barrier absorbing trooper or weapon damage does not reveal you or put you in combat, so you keep out-of-combat regen while farming behind it.
- **Reason**: Reveal and combat state come from damage taken/dealt; barrier damage does not count.
- **Checkable facts**: minion contact reveals; barrier damage does not reveal or start combat: not in our pages.
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank) + 2 Reddit commenters (1
  thread): Dreamer [yt-yEIh0cOCwYI], Reddit user [rd-1yik0a9 c:19tz8fhy4z140], Reddit user [rd-1yik0a9
  c:19u0e3f90yjqb].
- **Who disagrees**: none found (Reddit user calls the test half-done).

### Check abilities' objective damage before relying on them to push
- **Principle**: Some abilities deal reduced damage to objectives (e.g. Hyper Beam), so check before planning pushes around a hero's spells.
- **Reason**: Per-ability objective damage modifiers exist and change by patch.
- **Checkable facts**: Sinclair bolts' 50% objective reduction reverted: not in our pages.
- **Who says it**: Reddit only: no named creator + 2 Reddit commenters (1 thread): Reddit user, Reddit user
  [rd-1ybmkrq].
- **Who disagrees**: none found.

### Ban the strongest hero of the patch, not your counters
- **Principle**: State: ban phase. Ban the strongest meta hero (at the time Geist (?) or Wraith).
- **Reason**: You can dodge a counter by playing another lane; you cannot stop a hero like Wraith getting strong, whereas tanky heroes can at least be stopped from doing things.
- **Checkable facts**: none.
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 1 state a rank): AShires [yt-sbHLsjvtn-A].
- **Who disagrees**: none found (argues against League-style counter bans).

### For split pushing, pick heroes whose summons push on their own
- **Principle**: For ratting objectives, pick heroes whose summons walk lanes and hit troopers and towers (Graves).
- **Reason**: Summons apply pressure without you being there.
- **Checkable facts**: Graves summon ~15 s cooldown, 2 melee creeps: differs: source says ~15 s and 2 creeps, our page says Jar of Dead has 4 charges, 13 s charge delay, 4 Deadheads (`out/heroes/graves.md`).
- **Who says it**: Reddit only: no named creator + 1 Reddit commenter (1 thread): Reddit user [rd-1ybmkrq].
- **Who disagrees**: none found.

### Go into each game with a focus
- **Principle**: Pick defined focus areas for the game (e.g. poke hard in lane) and keep asking yourself questions.
- **Reason**: A defined focus keeps you off autopilot.
- **Checkable facts**: none.
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 1 state a rank): Nik Krajnc (coach)
  [yt-u_Sieyq31sQ].
- **Who disagrees**: none found.

