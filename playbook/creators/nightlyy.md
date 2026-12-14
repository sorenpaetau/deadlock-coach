# Nightlyy: how they decide a purchase

> Source notes for `playbook/BUYING.md`, the book that synthesises all eleven creators. Read that first; this page is the evidence behind it.

> One player's method, opinion layer. Not a rule. Nightlyy, a small YouTube channel ("Why You Suck at Deadlock"
> series). Level: **unknown**. No rank is stated in the video or in the source header (`claimed_rank: not stated`);
> the creator calls it "a small channel". Do not treat this as strong-player advice.
> Videos: m2AAaMPxBAA "Why You Suck at Deadlock | Itemization", 2026-12-02, **post-patch** (after 2026-11-26),
> 2,129 words, 10:20. Read in full: m2AAaMPxBAA.
> Timestamps below are approximate (word position / total words x duration).

## How they decide a purchase

The video has an explicit order (build choice, then counter-buying, then spikes and stacking, then late game).
Within counter-buying the three questions are stated in this order. Steps 4-8 are the video's order; that a player
should apply them in this order each shop visit is our reading.

1. **Pick a build you will actually play, from someone who thought about it** (~1:00-3:30). Avoid builds generated
   from item win rates with no context. Then play the style the build is for: a frontline build played from the
   back line, or a pick build that never looks for picks, wastes the items.
2. **Look at the enemy lineup at the start of the game and again regularly, and reflect on your fights** (~5:06).
   Three questions: "who are you dying to? Who is escaping? And who is the enemy's biggest threat?" (m2AAaMPxBAA).
3. **Answer with an offensive or a defensive counter item** (~3:38-5:06).
   - Offensive ("play extremely aggressive against specific characters"): Slowing Hex against heroes who rely on
     movement to burst and escape, Disarming Hex against gun carries, Silence Wave, Knockdown or Phantom Strike
     against flyers, Cursed Relic.
   - Defensive: Dispel Magic against damage-over-time effects and against the enemy's offensive items,
     Counterspell against big ultimates and high-damage abilities, Warp Stone to escape, Metal Skin against burst
     gun damage, Healbane if the enemy heals a lot.
   - Bind actives to a comfortable key: an active you do not press is souls wasted.
4. **Read the enemy's damage type and the enemy's resists** (~5:35). Buy resist against the damage type that is
   hitting you. Then look at their resists: if your damage type is already resisted heavily, pivot to the other one
   instead of buying more of the same.
5. **Shut down a hyper-fed carry** (~6:04). If one enemy is carrying alone, Cursed Relic and a pick on that player
   is the plan: he is worth many souls, has a long respawn, and the rest of the team cannot fight without him.
6. **Build toward the 4.8k spikes** (~6:33). Rush the 4.8k spike in your damage type, unless you are hard losing
   lane or dying a lot; then buy one or two sustain items first. Everyone should also reach the 4.8k Vitality
   spike; an enemy who has not is squishy and is the one to focus.
7. **Diversify because of diminishing returns** (~7:31-8:00). After the main spike, the next 4.8k in another
   category gives more per soul. Same for stacking resist or range. And look at your own team: if it is mostly one
   damage type, build the other so the enemy cannot answer you all with one resist.
8. **Late, long games: utility and survival before a fifth damage item** (~8:44). Unstoppable or Indomitable
   first, Refresher on heroes with team-fight ultimates, one or two 6.4k defensive items for frontliners or players
   being focused.
9. **Slots and selling** (~9:28). Sell an 800 or 1.6k item to make room for an expensive one rather than sit on
   souls because you are "slot locked". If a fight is coming and you need an item now, sell a cheap one to get it.

## How it connects to the state of the game

- **Losing lane / dying a lot** -> delay the damage spike, buy one or two sustain items first.
- **Enemy without their Vitality spike** -> a target, not a purchase: focus them.
- **One enemy hyper-fed** -> one targeted item (Cursed Relic) and a pick plan; killing him opens Mid Boss or a
  base siege.
- **Comeback**: counter-buying is named as "how you come back from a soul deficit, how you shut down a carry, and
  how you win team fights" (paraphrased list).
- **Very long, low-rank games** (he says these can go past an hour in lower ranks) -> everyone is rich, so the
  marginal damage item is worth little and being one-shot or locked down decides the game.
- **Team composition** -> your own team's damage mix sets which damage type you lean on.

## Worked examples

- **Drifter vs Victor at equal souls** (~0:00-0:40). Victor had no bullet resist; Drifter had
  Hunter's Aura and Bullet Resist Shredder, pushing Victor's bullet resist below zero, plus Bloodscent against an
  isolated, low target. Drifter wins although Victor had more health. Lesson given: item knowledge decides even
  fights.
- **Spirit build into high spirit resist** (~5:35). Enemy all at 40%+ spirit resist with Spellbreaker: pivot to gun,
  or to Siphon Bullets or a shred item such as Escalating Exposure. Mystic Reverb there is "a poor buy" despite its
  6.4k price.
- **Spirit Lash into many tanks** (~8:00). He would switch to gun and rush Siphon Bullets.
- **Selling to buy** (~9:28). Want a 6.4k item, holding a 1.6k item: sell it and you need 5.6k, not 6.4k.

## Principles, reasons and our check

**Counter the specific threat (who kills you, who escapes, who is biggest).** **Their reason.** Counter items are
cheap relative to the fights they decide. **Mechanism in the files.** The named items do what he says: Slowing Hex
silences movement-based items and abilities (`out/items.md`, Slowing Hex); Cursed Relic silences, disarms and
blocks item use for 3.25 s; Metal Skin gives bullet immunity; Dispel Magic purges non-ultimate negative effects.
**Our check:** holds. His price "a mere 3.2k" is typical but not universal: Slowing Hex and Healbane cost 1,600,
Cursed Relic and Phantom Strike 6,400 (`out/items.md`).

**Spellbreaker is for high spirit damage, not CC.** **Their reason.** It is meant to blunt big spirit hits (he
names several heroes' spells). **Mechanism in the files.** Spellbreaker reduces the next spirit hit above 175
damage by 65% (9 s cooldown), and also has 18% Spirit Resist and **25% Debuff Resist** (`out/items.md`,
Spellbreaker). **Our check:** holds with a condition. Its main effect is against big spirit hits, as he says, but
"nothing to do with CC" goes too far: its 25% Debuff Resist does shorten negative effects, CC included.

**Resists stack with diminishing returns, so diversify.** **Their reason.** Spirit Resilience plus Enchanter's Emblem
gives 43%, not 48%. **Mechanism in the files.** Spirit Resilience 30%, Enchanter's Emblem 18% (`out/items.md`);
resists combine multiplicatively, 1 - 0.70 x 0.82 = 42.6% (`ontology/mechanics/damage_and_stacking.md`, lines
83-87, from the wiki). **Our check:** holds.

**Investment bonuses also diminish past 4.8k.** **Their reason.** 4.8k Spirit gives 38 Spirit Power; doubling it
needs over four times the souls. **Mechanism in the files.** Spirit bonus is 38 at 4,800 and 75 at 22,400 (4.67x
the souls), 100 at 28,800 (`ontology/mechanics/economy_and_slots.md`, investment table). **Our check:** holds.

**Pivot damage type when the enemy has stacked resist against yours.** **Their reason.** More of a resisted
damage type adds little. **Mechanism in the files.** Resist reduces damage multiplicatively; shred is subtracted
after resist is combined and can push it below zero (`damage_and_stacking.md` lines 83-87). **Our check:** holds;
note that shred (Escalating Exposure, Mystic Vulnerability) is his alternative to pivoting, and shred is worth
more against high-resist targets by the same rule.

**Rush your 4.8k damage spike, but sustain first if losing lane.** **Their reason.** 4.8k is the biggest jump.
**Mechanism in the files.** The 3,200 -> 4,800 step is the largest in every category (Weapon 18 -> 46, Spirit
19 -> 38, Vitality 20 -> 38; `economy_and_slots.md`). **Our check:** holds for the size of the spike; "rush it
unless losing lane" is judgement.

**An enemy without the Vitality spike is squishy; focus them.** **Their reason.** They lack the HP jump.
**Mechanism in the files.** Vitality investment is 38% of base HP at 4,800 vs 20% at 3,200 (`economy_and_slots.md`).
**Our check:** holds as a mechanism. Seeing whether an enemy has crossed 4.8k Vitality needs their item list.

**Late game: Unstoppable or Indomitable before more damage.** **Their reason.** Extra damage is wasted if you get
CC'd into a one-shot. **Mechanism in the files.** Unstoppable gives immunity to stun, silence, sleep, root and
disarm for 5.5 s. Indomitable automatically cleanses the next stun, chain, immobilise, sleep, silence or fear, once per cooldown, and gives a barrier (`ontology/mechanics/removal_and_immunity.md`; `out/items.md` lacks this item's description).
**Our check:** holds for both. Indomitable answers one lockdown per cooldown, not a chain of them, and not disarm or slows.

**Sell cheap items rather than hoard souls.** **Their reason.** Sell value is half, so the net cost of the swap is
lower than it looks. **Mechanism in the files.** Sell ratio 0.5 (`economy_and_slots.md`); 6,400 - 800 = 5,600 as
he says. Full refund if sold before leaving the shop area (wiki, same file). Selling also loses that item's
investment bonus (same file). **Our check:** holds; the lost investment bonus is a cost he does not mention.

## Conditions and limits

- Level unknown; the long-game advice is explicitly about **lower-rank** games that drag past an hour.
- Post-patch video, but nothing in it depends on 2026-11-26 numbers except item prices, which match the files.
- The list of counter items is general, not tied to a match he walks through; only the Drifter/Victor clip is a
  real situation.
- He does not say how many counter items is too many (compare beyondwilly: one or two).

## Typical specific answers they give (lookup, not method)

- Against movement-reliant burst heroes (Mina, Lash, Danny named): Slowing Hex, because it stops their movement
  abilities. (m2AAaMPxBAA)
- Against gun carries: Disarming Hex. (m2AAaMPxBAA)
- Against flyers: Knockdown or Phantom Strike. (m2AAaMPxBAA)
- Against DoTs or the enemy's offensive items: Dispel Magic. (m2AAaMPxBAA)
- Against big ultimates and high-damage abilities: Counterspell. (m2AAaMPxBAA)
- Against burst gun (Haze ultimate named): Metal Skin. (m2AAaMPxBAA)
- Against heavy healing: Healbane. (m2AAaMPxBAA)
- Against one hyper-fed carry: Cursed Relic plus a pick. (m2AAaMPxBAA)
- Against teams at 40%+ spirit resist with Spellbreaker: pivot to gun, Siphon Bullets or Escalating Exposure; not
  Mystic Reverb. (m2AAaMPxBAA)
- Against many tanks as Spirit Lash: pivot to gun, rush Siphon Bullets. (m2AAaMPxBAA)
- Heroes with team-fight ultimates (Lash, Dynamo), long game: Refresher. (m2AAaMPxBAA)
- Spellbreaker "is not an anti-CC item": partly contradicted, it carries 25% Debuff Resist (`out/items.md`).
