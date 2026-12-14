# Buying: how to decide what to buy in Deadlock

> **What this is.** The method half of the opinion layer: one book on how to think a purchase through, synthesised
> from eleven named creators and coaches. Every game number in it comes from our own fact pages and the game files
> (build 6913: `out/items.md`, `ontology/mechanics/`, `ontology/heroes/`). No number comes from a creator; where
> one of them stated a number the files contradict, the files' value is used.
>
> **What it is not.** Not game fact, not a list of builds, not a consensus. Eleven people are eleven people. Seven
> claim a high rank or a coaching job themselves, four state no level at all, and nobody's level is verified (see
> "Who these people are"). When this book and the fact pages disagree, the fact pages win.
>
> **Sources.** One page of source notes per person in `playbook/creators/` (videos, timestamps, every fact check),
> lined up in `playbook/creators/README.md`. Raw transcripts are in `data/sources/` (not in git). The patch that
> matters is 2026-11-26 (hotfixes to 11-30). Much of the method material was recorded before it; the appendix
> marks which. Written 2026-12-14; log in `logs/2026-12-14_buying_bible.md`.

**How to read it.** Each chapter opens with the question a player asks at the shop, then gives the reasoning, the
mechanics under it, where the eleven disagree, and one or two of their own examples reduced to state, reasoning
and buy. A name in brackets means that person says it; it does not mean the others agree. Disagreements are
written as forks, because the choice usually hinges on something about your game. Each chapter ends with one line
on what would have to be known about a live match to answer its question.

Chapters: 1 the shape of the decision · 2 what your hero is for · 3 reading the game · 4 the build as plan and
menu · 5 spikes and spending steps · 6 windows and tempo · 7 ahead and behind · 8 answering the enemy: whether,
and with what · 9 who buys it, when, how many · 10 slots and selling · 11 buying when you cannot see everything ·
12 afterwards. Then what the eleven do not cover, who they are, and an appendix of typical answers.

---

## 1. The shape of the decision

*What am I trying to make happen in the next few minutes, and what does this hero need for it?*

A purchase is a move in a position, not a reply to one piece. "Their Haze bought a gun item, so I buy bullet
resist" is the knight-here, bishop-there way of playing. The better question is what your team is trying to do
next (take the rift, survive a dive, kill the one rich enemy, farm safely to a spike) and which item moves that
forward on this hero. The eleven disagree about plenty of items and about very few questions:

- What is this hero for? (chapter 2)
- What is this game asking of it? (chapter 3)
- What was the plan, and does this game give a reason to bend it? (chapter 4)
- What is the next step in power, and what does it cost? (chapter 5)
- What is about to be fought over, and who is winning? (chapters 6 and 7)
- Does something on their side need an answer, from me, now? (chapters 8 and 9)

Poshypop's worked examples all follow one line: what is the threat or the opportunity, what can my hero do about
it, how long does the window last, what does it cost, and does it finish a spike.

**Where to start.** Midknight, AShires, Nightlyy and WhichWireDL start from the build and its spikes and treat
the rest as deviations. HERESY, GuyWitaMustache, AndrewChicken and Cac2510 start from the enemy, because their
videos are about situational buys. Deathy starts from what the patch made common and then checks whether this
match follows it. Poshypop reads the enemy, then his own hero, then asks whether one can exploit the other.
pot_dl, coaching, starts from an item the student already owns and asks whether it paid. This is less of a
disagreement than it looks: the first group describes the plan, the second the reasons to leave it.

**Why the same item is a different move at different times.** Respawn is 8 seconds until 5:00, climbs to 38
seconds at 20:00, is 70 seconds at 30:00 and caps at 90. From 10:00, a player richer than the enemy team's average
waits a further 6 to 22 seconds, the top of that range at 20% richer late in the game. The base bounty for a kill
is 200 plus 50 per minute: 700 at 10:00, 1,200 at 20:00. Poshypop calls this stakes: how far you can safely go
shrinks as respawns lengthen and as you become the rich one, and what you carry (health, ultimate, items, souls)
decides what you can do, not what the map happens to offer. Greed at 8 minutes risks about 15 seconds; the same
greed at 28 minutes risks a minute and the fight that happens without you.

*Example (AShires, spirit Lash).* State: 7,500 souls, his team holds the Rejuvenator, a rift is about to spawn;
the enemy has tethers, marks and a sleep. Options: Dispel Magic, Unstoppable, Spirit Burn. Reasoning: with the
Rejuvenator the next fight is already tilted his way, so a second ultimate is worth more than safety. Buy:
Refresher. Elsewhere he names his own mistake: a damage item before a Mid Boss fight in which his ultimate was
the play, when Unstoppable would have served the team better.

**A coach needs to see:** the clock; the team soul difference; my souls against the enemy average; which
objective is contested next and how soon.

---

## 2. What is your hero for?

*What does this kit do, what does its damage scale with, and can it use the item I am looking at?*

All eleven ask this in some form. An item is never good in general; it is good on someone. Their checks:

- **Do the stats convert?** AShires goes through an item stat by stat against the kit: do my abilities scale with
  this, can I apply the effect from where I stand, do I use the thing it speeds up. AndrewChicken says the same
  of items that are strong on paper and give a hero nothing it needs. Poshypop's mismatch example is Suppressor
  on Venator: it applies its slow through spirit damage, and by his account Venator deals almost none (in our
  files only one of Venator's abilities scales with Spirit Power).
- **Can I trigger it yet?** Some items are gated by a damage threshold. Mystic Burst adds 40 damage to abilities
  that deal more than 80; Tankbuster adds 40 plus 7.5% of the target's current health to abilities that deal more
  than 165. Whether your ability clears the gate at your Spirit Power is arithmetic, and it sets the order of
  your first buys.
- **What can this hero not live without?** HERESY: some heroes are so exposed in one spot that a situational
  item is core for them. His example is Wraith buying Dispel Magic against even one slow, because she is helpless
  without her teleport.
- **How much health do I have?** Resists are worth more the more health they multiply (HERESY). Effective health
  is health divided by (1 minus resist): 30% spirit resist adds about 430 effective health to a 1,000-health hero
  and about 860 to a 2,000-health one. So he has squishy heroes avoid damage outright (Warp Stone, Counterspell,
  Dispel Magic, Ethereal Shift) and leaves resists to the durable.
- **Does it fit how I fight?** pot_dl distrusts an item whose value needs the hero somewhere it should not be:
  Arctic Blast on Celeste can kill a mobile squishy hero, but a squishy flyer has to stand in front of the enemy
  to land it. He prefers items that multiply what every ability already does.
- **Do I scale, or play tempo?** Midknight: scaling heroes buy farming speed first, tempo heroes buy what
  snowballs kills.
- **What is my role on this team?** AndrewChicken and GuyWitaMustache both sort counter-buying by role (chapter
  9). Poshypop's four pillars (area damage, crowd-control immunity, lifesteal, single-target damage; buy the ones
  the kit lacks) is a late-game checklist for carries and should not be read onto a support or a tank.

**The guard rail.** Poshypop warns against forcing a build your hero is bad at because it beats the matchup on
paper (his example: gun on Rem into a tanky lane). Play to what the hero does, or let the lane partner win it.

Two notes on scaling. AndrewChicken observes that every spirit ability gains damage per point of Spirit Power,
so spirit builds converge on one core, while gun and Vitality buys vary far more by hero and enemy. Midknight
argues gun items scale later than spirit items: percent weapon damage multiplies a bullet damage that grows with
every level, while the flat Spirit Power on an item never changes. The files agree with a condition: levels add
Spirit Power too (1.1 per level for most heroes), and percent Spirit Power items do multiply.

*Example (AShires, spirit Lash, first buys).* State: choosing between Extra Spirit and Mystic Burst. Reasoning:
Flog deals 65 plus 0.85 per Spirit Power. With Mystic Burst alone that is about 71, under the gate of 80, so the
item does nothing on Flog; with both items it is about 83. A Ground Strike from height clears the gate on its
own. Buy: Extra Spirit first if the lane starts on Flog, Mystic Burst first if it starts on Ground Strike.

*Example (Poshypop, Wraith against Mina).* State: lane against Mina, who has the lowest base health in the game
(630). Reasoning: she is hard to hit with a gun (his read; our files hold no hitbox sizes), while Card Trick
locks on and deals spirit damage into a small health bar. Buy: spirit items and an early Card Trick upgrade, the
gun spike later. Into a big, tanky laner the same reasoning points the other way. It illustrates the question;
it is not a rule about Wraith.

**A coach needs to see:** my hero's abilities with their scalings and the thresholds they clear at my current
Spirit Power; base health and mobility; my role on this team; what the loaded build is built around.

---

## 3. Reading the game you are in

*Who is ahead, who is rich, what do their heroes have in common, and what is actually killing me?*

**The score.** In lane there are two inputs, the matchup and the score in kills and souls, and the score can
override the matchup: two kills and a soul lead beat a lane that is worse on paper (Poshypop). A lead matters in
proportion to total souls; 500 is a lot at 2,000 each and nothing at 50,000. After lane the read is the team gap
and your place in it. None of the eleven gives a number for "behind". The game files offer one landmark: several
catch-up rules reach full strength at a 20% net-worth gap to the enemy (the respawn penalty on the rich, the
trailing team's rift bonus, faster securing of a trailing player's souls). Below that it is a slope.

**Who is rich, and do they matter?** Per-enemy souls find the candidate; they do not settle it. GuyWitaMustache
separates net worth from impact: a rich support holding team-saving actives, a carry split-pushing a far lane,
or an enemy you will not meet is not worth an item. Poshypop finds the problem hero by souls and by damage in
fights, then reads that player's ability points, items and kit to ask why they are a problem. Midknight weights
the enemy who is fed and killing you above any enemy an item is good against in theory.

**What their team shares.** Count, do not guess: how many of the six deal mostly gun, spirit or melee damage
(Cac2510 before leaving base, pot_dl before any resist item, AndrewChicken as gun-heavy, spirit-heavy or
control-heavy). Poshypop: five gun heroes make the answer obvious, two do not. Deathy adds that heroes are not
builds: look at the enemy's items across the top of the screen and count the weapon items actually bought,
because what people build varies with patch, rank and region. Then the other shared traits: reliable crowd
control, healing, damage over time, movement abilities, flyers. HERESY counts sources here as well; one Infernus
is not a damage-over-time team.

**What is killing me, as a mechanism.** Nightlyy asks three things: who am I dying to, who is escaping me, who is
their biggest threat. Cac2510 names the mechanism, not only the hero: on Apollo he dies when anti-heal cuts the
healing his kit lives on, or when crowd control stops him casting, and the two have different answers. pot_dl
asks how the damage arrives, as many medium hits or a few big ones, because items differ on exactly that.
HERESY's general picture is that spirit damage splashes all fight long while gun damage comes in bursts from one
or two heroes; the damage-share figure he supports it with predates the patch and cannot be checked by us, and
Deathy says the patch made gun more common. Read your own deaths, not the average game.

Two reads of yourself belong here. Are you dying on repeat (Poshypop)? And are you the one the enemy is building
against (Cac2510)? When they buy Slowing Hexes and Cursed Relics for you, your job in the fight has changed.

**Why this is worth the time.** A resist reduces only the damage type it names, and multiplies health that has to
be there. An answer bought on a wrong read is not a weaker answer; it is close to an empty slot.

*Example (Midknight).* State: the enemy's Pocket and Mina are both good Slowing Hex targets, but both are
behind; their fed Bebop keeps hooking you. Reasoning: value against two enemies who are not deciding fights is
worth less than an answer to the one who is. Buy: Reactive Barrier, not Slowing Hex.

*Example (pot_dl, coaching a Celeste).* State: the student buys Plated Armor; only Paradox and Haze on the enemy
team deal gun damage. Reasoning: Plated Armor works on bullets and does nothing against spirit. Buy: Witchmail
if the spirit damage arrives as many hits, Spellbreaker if it is mostly one fed Paradox's big ones. Later Haze
becomes the most-fed enemy and Plated Armor becomes a sound buy: the read changed, so the answer did.

**A coach needs to see:** the team soul gap and each player's souls; each enemy's kills, deaths and items; the
enemy damage mix as built (weapon against spirit spend); the enemy's crowd control, healing, damage-over-time and
movement abilities; for my deaths, the killer, the damage by source and type, and the size of the hits; whether
enemies have bought items aimed at me.

---

## 4. Your build is a plan and a menu

*Why is the next item on my build there, and what else could fill that slot in this game?*

A build is somebody's plan for the hero, made in advance, with the value arithmetic already done. It is also a
menu. Our own match data says the same from outside (measured, not opinion): of 171 players with a fetchable
build in 25 top-rank matches, 158 bought almost only items from it, yet only about a third of what it lists.

The method is mostly Poshypop's. Know why each item is where it is, and never buy without at least a moment's
thought about it. Then adapt from inside the plan: if the aggressive version is getting you killed, insert one
defensive item and carry on to the damage spike; if the safe version is winning, drop the remaining defensive
items for damage. He is explicit that this is not switching to another build.

Deathy gives the mechanical form: put the new item in place of an item of the same category, and keep the order,
because people wreck their order when they bolt situational items on. The files add a reason he does not state:
spending bonuses count souls per category (chapter 5), so a like-for-like swap leaves your spike timing where it
was. HERESY supplies the test for any optional item: does it beat the core item it pushes out? Nightlyy adds a
condition on the build itself: pick one you will actually play, since a frontline build played from the back
wastes its items. WhichWireDL keeps a section in his builds for when the main plan has failed.

**Where they disagree: follow a build, or make your own?**
- Midknight starts from a vetted build, judged by who made it, by its win rate (with care: hard heroes and hard
  builds win less) and by red flags such as no Vitality spending step.
- Deathy tells new players to follow a popular build left to right and says adapting is for players who
  understand the items. Nightlyy wants builds by people who thought about them, not lists made from win rates.
- WhichWireDL says to stop copying: a build you made and understand does better than one you were handed.
- The fork: if you cannot say why the next item is there, follow the build and learn its reasons; if you can,
  treat it as a menu. The choice hinges on item knowledge, not on rank.

*Example (Poshypop).* State: aggressive build, no kills and five deaths. Reasoning: stop the bleeding without
abandoning the plan. Buy: one defensive item now (his example is Spirit Shielding), then skip the later
defensive items and play for the damage spike.

*Example (Deathy, a Calico build after a patch that made guns common).* State: the build lists Spirit Strike,
Trophy Collector and Hunter's Aura; the lane shoots a lot. Reasoning: swap like for like so nothing else moves.
Buy: Rusted Barrel for Spirit Strike (both Spirit, 800), Battle Vest for Trophy Collector (both Vitality, 1,600),
Heroic Aura for Hunter's Aura (both Weapon, 3,200). He adds that the swaps are not always better; they show how
to fit an item in.

**A coach needs to see:** the loaded build in order, with what is already bought and the author's notes; what job
the next item does in the build; the other items of the same category and tier.

---

## 5. Spikes and the spending steps

*What is the next real step in power I can reach, and what does it cost to get there?*

**Power arrives in steps.** Midknight's list: the first tier 1 and 2 items, the first tier 3, the first tier 4,
and the spending steps. Each further item of a tier is a smaller relative jump. You fight on a spike and farm
toward the next.

**The spending steps.** The game pays a bonus for souls spent in each category, and the step from 3,200 to 4,800
is the largest in all three. Six of the eleven name it outright (Midknight, AShires, Cac2510, Nightlyy,
WhichWireDL, Poshypop).

| souls spent in the category | Weapon (% weapon damage) | Vitality (% of base health) | Spirit (Spirit Power) |
|---|---|---|---|
| 3,200 | 18 | 20 | 19 |
| **4,800** | **46** | **38** | **38** |
| 6,400 | 54 | 42 | 45 |

The Vitality bonus applies to base health, so it pays even through items with no health on them: AShires reaches
it on Lash with two such items, and 740 starting health becomes 1,021. Selling an item removes its souls from
the count. Order is by hero: AShires takes his damage category to 4,800 and then Vitality; Poshypop usually takes
gun and spirit first and skips a category the kit does not use; Midknight wants every hero on the Vitality step
by about 18 minutes, Ivy excepted. Past 4,800 the returns thin: the next 1,600 in Weapon adds 8 points where
finishing Vitality adds 18. That is Poshypop's rebalancing rule and Nightlyy's reason to diversify.

**Small before big.** Midknight's case: tier 1 and 2 items give the most per soul, only the slot limit stops you
building from them alone, and saving 6,400 leaves you weak the whole time for a spike not much larger than the
small items would have given. When you do save, buy the component first, since an upgrade costs only the
difference. Chapter 6 has the case for saving.

**Flat now, scaling later.** A flat number is a large share of a small health bar and a small share of a big one
(Midknight, WhichWireDL, Poshypop). Grit's 200 barrier is a quarter of an 800-health hero and a tenth of a
2,000-health one; 45 bonus damage on a headshot is a lane number. Percent weapon damage grows with you.
Percent-health damage grows with the enemy, which is why Midknight calls an early Tankbuster a red flag. Shred is
worth more the more resist there is (chapter 8). Multipliers come after the base they multiply: 20% cooldown
reduction is 25% more casts of whatever your abilities already do.

**The breakpoint item.** AShires' term for the one item that makes the kit work. For spirit Lash it is
Tankbuster delivered by Flog, which needs Flog above 165 damage (fully upgraded it is 145 plus 0.85 per Spirit
Power, so about 24 Spirit Power). Both 4,800 steps plus the breakpoint is his strongest early mid-game timing.

**What an upgrade really costs.** Midknight values an upgrade by what it adds over the component. Close Quarters
(800) gives 20% close-range weapon damage and 20% melee resist. Point Blank costs 2,400 more for another 30%
weapon damage, 10% melee resist, 75 health and a slow. He would not pay 2,400 for that bundle on its own, so on
most heroes it is an upgrade for when the slots are full.

**What the numbers hide.** Midknight again: "people very, very frequently overvalue items with quantitative
stats". An item whose effect shows on the damage graph gets bought; a silence that decided the fight shows
nowhere. Deathy reads the whole stat line, not the headline (Rusted Barrel carries 60 health on an 800-soul
Spirit item). AndrewChicken asks whether an item pays without the enemy's cooperation. A coach with a calculator
has exactly the bias Midknight describes, and should say so when it recommends on arithmetic.

**When not to chase the spike.** If the lane can kill you, sustain comes first (AShires, Nightlyy, WhichWireDL,
Cac2510; Poshypop: do not tunnel on spikes). AShires picks it by how he is struggling: Healing Rite if he can get
out of sight to use it, Extra Regen if he is at half health and staying, Grit only when healthy and about to
trade.

**Where they disagree: cooldown items.** AShires finds them low value in his games: fights happen at objectives
several minutes apart, and his ultimate (135 to 170 seconds) is back for each one without help. He says this may
only hold at high rank. pot_dl wants them on Violet, whose kit runs on cooldowns. The fork: if your damage is
your ability rotation, or fights in your games come faster than your key cooldown, cooldown multiplies
everything; if you need one big ability per objective fight and it is already up, it is a wasted slot.

*Example (Poshypop, coaching an Infernus).* State: 800 souls past the Weapon 4,800 step, Vitality short of its
own. Reasoning: the next 800 in Weapon buys a thin slice; the same souls toward Vitality's 4,800 buy the biggest
step on the table. Buy: toward the Vitality step.

*Example (Midknight).* State: about 2,800 souls, the item costs 3,200, a rift is coming. Reasoning: be on the
spike for the fight, not 400 short of it. Buy: farm one camp, buy, then go.

**A coach needs to see:** souls in hand and income rate; souls spent per category and the distance to each next
step; which candidates complete a step; components owned and what each upgrade would cost; which ability
thresholds my hero clears now.

---

## 6. Windows and tempo

*What is about to be fought over, and will this purchase be on me when it is?*

**Spend before the fight.** Souls in the bank add no item stats and no spending bonus (levels are separate; they
count souls earned). So nearly everyone says to arrive at an objective fight with the souls spent (Midknight,
AShires, Deathy, pot_dl, Cac2510, Poshypop, HERESY, GuyWitaMustache). The clock that sets those fights is in the
files: the Urn at 10:00 and every 5 minutes; the rift at 12:00 give or take a minute, then every 7 minutes,
announced 60 and 20 seconds ahead; Mid Boss back 7, then 6, then 5 minutes after each kill.

**The bag, precisely.** Most of them add a second reason: die with unspent souls and you hand them over. The
files narrow this. Only unsecured souls (camp souls, until they convert) drop on death, and unsecured souls are
spent after secured ones. So buying protects a bag only once you have spent past your secured balance. Short of
that the bag is still on you, and what protects it is time (roughly four minutes for 1,000 at 10:00, by our
arithmetic from the files) or not dying.

**Tempo buy or scale buy.** Poshypop and Midknight use the same word. Shortly before a fight that matters, buy
what makes you stronger now, even if it is not the item you want most. Right after Mid Boss or the Urn, when
nothing is contested for a while, save toward the item that scales. If you are a few hundred short, a camp closes
the gap (Midknight). Buy at the nearest shop and go to base only if you also need to heal (Deathy, Midknight,
pot_dl). AShires marks the edge: with Mid Boss ten seconds away, buying beats standing in a fight you are
useless in; once the fight has started, being there beats shopping, whatever you are carrying.

**Windows the enemy gives you** (Poshypop). An enemy ultimate on cooldown is a long window, two to three and a
half minutes on the hero sheets we checked (Lash, Haze, Seven): buy the aggressive item and fight while it is down. Low enemy health is a short one,
about a wave (30 seconds before 20:00), because the next wave's healing pickup tops them up. A soul lead is a
window between your spike and theirs. A window that closes before you are back from the shop is not one.

**The kind of fight decides the kind of item** (GuyWitaMustache). He expects Mid Boss fights to be short, close
and decided by burst, so he wants items that switch something off entirely; rifts, Walkers and base pushes run
long, so he wants items that grind (anti-heal, resists). Nothing in our files describes fight length by
objective, so this stays his judgment. Poshypop's list for Mid Boss is close to it: the answer to the one
ultimate that would wreck the pit, and area damage for the fight after. HERESY has tanky heroes buy Unstoppable
just to be able to stand in that fight.

**Items for a lopsided game.** AShires treats Refresher (reset all cooldowns, once every 300 seconds) as worth
it only when the state is already tilted: far ahead, holding the Rejuvenator, or far behind and needing two
ultimates to get back in. In an even game he buys damage or Unstoppable.

**Where they disagree: buy small now, or save for the one item?**
- Midknight's general case is against saving (chapter 5). GuyWitaMustache agrees for counters: at 19 minutes
  against a dangerous Lash, with 6,400 out of reach, a cheaper answer now beats the better answer later.
- Poshypop's case for saving: when you cannot win what is in front of you, cheap items will not change that, so
  save for the one item that does and play passive until it lands. Deathy also saves when no fight is planned,
  or when the Rejuvenator makes greed safe.
- The fork. If a fight you have to join arrives before you could afford the big item, buy the best thing you can
  afford for that fight. If nothing is contested for a while and you are losing the small exchanges anyway, save
  for the item that changes them, buying its component on the way if it has one that helps. It hinges on two
  numbers, seconds until the next forced fight and seconds until you can afford the item, and on whether the
  cheap option changes anything at all.

*Example (AShires).* State: a rift fight is coming; he wants a 6,400 item and can afford 3,200. Reasoning: what
counts is the strongest thing he can hold for this fight. Buy: Dispel Magic now. He then keeps it for an effect
that threatens him and does not burn it on a stun that does not.

*Example (Poshypop, gun Ivy).* State: a lane she cannot win, against Vindicta. Reasoning: flat damage is worth
most while health bars are smallest, and Tesla Bullets (3,200; 33 shock damage a proc) is the first item that
changes the lane. Buy: nothing cheap; play passive and save for it.

**A coach needs to see:** the clock; the next objective and its timer (Urn, rift, Mid Boss alive or respawning,
Walkers standing); souls in hand, split into secured and unsecured; income rate, and so the seconds until each
candidate is affordable; enemy ultimate state and health where visible; distance to the nearest shop.

---

## 7. Ahead and behind

*Who is winning, why, and does that change the kind of item I buy?*

The eleven disagree most here. The mechanics first, since both sides argue from them. From 10:00 a player richer
than the enemy average waits up to 22 extra seconds to respawn, and kills on richer players pay a comeback bonus
(the files hold a multiplier but no formula we could establish). A trailing team gets help: from 8:00 its two
poorest players receive a trickle of the team's income, and up to 80% of the comeback souls of a teammate far
above the team average are redirected to those two. At the rift the trailing team captures in 6 seconds against
18 and gets more rift troopers; its bonus resist there was removed on 2026-11-30.

**Ahead.**
- Midknight leans defensive: your death feeds their comeback and costs a long respawn, and your level already
  gives you damage. He calls it a lean, and says players over-apply it.
- Poshypop, in lane: ahead in kills in a lane you can keep killing, take the damage version of the build and
  snowball. Later, he says, being rich is a responsibility, for the respawn reasons above.
- AShires lets himself buy greed when far ahead and, in the game where he says so, adds afterwards that the
  defensive item would have kept him alive. Deathy buys an income item after a strong start knowing it makes him
  weaker in fights now.
- GuyWitaMustache: ahead, buy the counters that reduce an enemy (resists and the like), and on a spirit nuker
  resist shred, because the enemies will be stacking resist against you.
- The fork. Ahead in lane before 10:00, in a lane you can keep killing: dying is still cheap (no rich-player
  respawn penalty yet, a base bounty of 450 at 5:00), so press with damage. Ahead as the rich one after 10:00:
  your death is the enemy's best play, so the item that keeps you alive through their answer keeps the lead.

**Behind.**
- Midknight and pot_dl lean offensive: defensive items do not win a fight you are behind in; you need the pick
  that brings you back.
- HERESY (after the patch): come back by killing their richest players, who pay more and stay dead longer, so
  active heroes buy pick items; and buy team-fight actives so the team can contest a rift it is poorer for.
- GuyWitaMustache: counter items are weak when behind. If you buy one, make it something that switches an enemy
  off (a disarm, a silence, Cursed Relic), not a defensive item; a spirit nuker who is far behind should stop
  trying to deal damage and buy lockdown for the team. His own Lash example below cuts against this.
- Poshypop: the catch-up rules favour a team's poorest players, so the broke heroes farm somewhere safe toward
  their next spike while the rich ones take the fights. A rushed Vitality step is worth less than it looks when
  behind; he prefers damage items that carry some health.
- Nightlyy calls counter-buying the way back from a deficit. WhichWireDL keeps a utility plan for a hero whose
  damage plan has failed.
- A narrower claim is easy to confuse with these: losing the *lane* means sustain or defence before the damage
  spike (AShires, Nightlyy, WhichWireDL, Cac2510, Poshypop's safe build). That is about surviving the next few
  minutes, not about a team deficit.

**The fork for "behind": it depends on why.**
- *One enemy keeps killing you:* one defensive item matched to that damage, inside the build, then back toward
  the spike (Poshypop; in lane, AShires and Nightlyy).
- *You are alive, and the fights are lost on paper:* damage, or a tool that sets up a kill on their richest
  player. A defensive item changes nothing here (Midknight, pot_dl, HERESY).
- *You are the poorest player on a team with a rich hero:* farm an isolated lane or the jungle to your next
  spike; the catch-up rules are paying you to (Poshypop).
- *Your hero's damage plan has failed:* lockdown and utility for the teammate who can still kill
  (GuyWitaMustache, WhichWireDL).
- *The team will fight the rift regardless:* team-fight actives such as Healing Nova or Heroic Aura (HERESY). If
  it will not, Poshypop's post-patch advice is to play for Walkers and comeback souls and leave the rift.

*Example (Midknight).* State: a Paradox keeps killing you and you want an early Spellbreaker. Reasoning: ahead,
the item protects a lead and your level supplies the damage; behind, it leaves you alive and unable to kill
anyone richer than you. Buy: Spellbreaker when ahead; when behind, the damage item.

*Example (GuyWitaMustache, against Lash).* State: Lash is the threat. Reasoning: a percentage cut of a huge
threat still leaves a big one, while a full stop is a full stop; against a weaker Lash a cut is enough and
frees you to act. Buy: behind, Counterspell to cancel the slam outright; ahead, Spirit Resilience or Spirit Sap.
The arithmetic holds: a resist divides damage and never removes it.

**A coach needs to see:** the team soul gap in percent and whether it is growing; my souls against my team's
average and the enemy's; who their richest player is and whether my team can reach them; my deaths and to whom;
whether my team is fighting together; rift and Mid Boss state.

---

## 8. Answering the enemy: whether, and with what

*Is something on their side worth one of my slots, and does my answer actually work?*

A counter item stops an enemy doing something; it does not add to what you do (AShires). It takes a slot and
souls from the build, so HERESY's test from chapter 4 applies to every one.

**First look for the shared trait.** One item that answers several enemies beats an item for one of six. They
call it common threads (GuyWitaMustache), overlap (AShires) or counting (Poshypop, pot_dl). Midknight wants
three or four enemies affected, weighted toward the fed ones and the ones killing you.

**Otherwise: is the one problem hero worth it?** GuyWitaMustache's test is cost against effectiveness: how much
stronger are they than you, is someone else more worth it, will you meet them, do they decide fights.
AndrewChicken: when one enemy is running away with the game, stop answering the team's average and answer that
player. Poshypop narrows it to the enemy who is both rich and hurting you.

**Then check the answer works.** Opinion most often outruns the files here, so each check comes with its
mechanics.

- *Does it remove what I think it removes?* Dispel Magic purges non-ultimate effects only, cannot be pressed
  while stunned or asleep, and has a 52-second cooldown. It does not answer an ultimate's debuff (Divine Barrier
  does), and against several stuns Cac2510 buys debuff resist to shorten them, since he cannot cleanse them.
- *Is my counter itself countered?* (AShires.) Metal Skin is a five-second active, and Cursed Relic removes
  non-ultimate buffs; Plated Armor is passive. Indomitable cleanses the next stun, root, sleep or silence and
  then waits 55 seconds, so a two-part lockdown gets through. Slowing Hex is removed by Dispel Magic. That cuts
  both ways: a 1,600 hex that forces a 52-second cooldown is a good trade (Midknight, AndrewChicken), and a
  target who owns the cleanse needs more than one hex.
- *Does it match how the damage arrives?* Witchmail reacts to spirit hits of 75 or more; Spellbreaker cuts one
  hit of 175 or more by 65%, every 9 seconds (pot_dl, WhichWireDL). Metal Skin suits bullet damage in a burst you
  can see coming (HERESY, Nightlyy, AndrewChicken).
- *Full stop or reduction?* GuyWitaMustache's hard and soft denial. A reduced lethal combination can still be
  lethal. An item that blocks the ability outright (Counterspell, Unstoppable, Ethereal Shift) has a timing
  problem in its place.
- *Does it pay without their cooperation?* (AndrewChicken.) Metal Skin guarantees five seconds without bullet
  damage; Return Fire pays only if they keep shooting you.
- *One damage type, or everyone who needs a gun?* (Deathy.) Bullet resist fades against heroes whose damage
  turns hybrid. A disarm answers anyone who has to shoot, including heroes whose spirit damage is built up by
  bullets. It does not stop a burn already on you.
- *Which answer fits what I want to do?* (Deathy, coaching an Ivy.) Inhibitor to duel their Vyper, Spellbreaker
  to survive area spirit damage. The same enemy list supports both; the plan picks.
- *Can my hero use it?* A counter you cannot apply is wasted (Poshypop). AShires will not buy Counterspell on
  Lash, who is in the air when he would need to parry. HERESY buys Knockdown only on a support with follow-up.
- *Is it already answered?* One fed gun hero justifies one bullet item; a second for the same hero is a wasted
  slot (pot_dl). Resists of one type multiply together, so the second adds less than its label.

**Their answer to you.** The mirror question (Midknight, Nightlyy, WhichWireDL): how much do they resist my
damage? Shred is subtracted from resist, so it is worth more against more of it. Against 50% resist, 16% shred
takes your damage from 50 to 66 in every 100, a 32% gain; against none it is 16%. Nightlyy's alternative, when a
whole team has stacked resist to your type, is to change damage type. Cac2510 buys spirit shred only when the
enemy stacks spirit resist.

**Where they disagree: a fed gun carry.** Each answer fits a different reading of the same problem.
- *A burst you can see coming* (an ultimate): Metal Skin (HERESY, Nightlyy, AndrewChicken). Haze's Bullet Dance
  lasts 3.5 seconds before her Spirit Power extends it; Metal Skin lasts 5.
- *On-hit build-up over a long fight* (Infernus, Wraith, Haze's stacks): Plated Armor, with a 50% chance to
  block a bullet's on-hit effects, and nothing to curse off (AShires). Our fact pages add, from the wiki, that
  on-hit effects still land through Metal Skin.
- *Much of that carry's damage is spirit procs:* Spirit Resilience first, bullet defence only once the carry is
  truly a problem (HERESY). The share he quotes cannot be checked from our files.
- *You are not the one being shot,* or your build has duration: Disarming Hex on the carry (AShires; Deathy,
  who notes that with Superior Duration it lasts 5.4 of every 16 seconds). AndrewChicken prefers a disarm or
  fire-rate slows to Metal Skin against Wraith, since most of her damage is spirit.
- *Many of them are on gun:* Heroic Aura, 17% bullet resist for everyone near you (Deathy).
- Two cautions. Midknight: never plain Bullet Resilience on a squishy hero. Poshypop: against a team with
  several Cursed Relics, a passive resist over Metal Skin.

**Where they disagree: Unstoppable or Indomitable.** Both cost 6,400. Indomitable is automatic and handles one
effect per cooldown; Unstoppable is 5.5 seconds of immunity that must be pressed before the stun lands. AShires:
Indomitable when you cannot predict the lockdown, Unstoppable when you can see it coming or there are several
sources. Midknight and AndrewChicken reach Indomitable through Reactive Barrier (1,600), the cheap first step
against one hook or sleep. HERESY treats Unstoppable as a late item, not before about 25,000 souls, Dynamo
excepted. It hinges on how many lockdowns they have, and on whether you will press the button in time.

**Where they disagree: Counterspell.** HERESY calls it viable every game (it parries abilities and item effects
on a 23-second cooldown, against Dispel Magic's 52), and GuyWitaMustache, AndrewChicken, Cac2510 and Nightlyy
use it against fight-deciding single-target ultimates. pot_dl watched a student get nothing from it and would
have bought damage; AShires and Deathy leave it off particular heroes. The parry window is 0.8 seconds. The
fork: if the ability is one you can read and your hero is placed to parry, it is the cheapest full stop in the
shop; if you are not parrying in practice, it is 3,200 souls of nothing, and chapter 12 is how you find out.

*Example (AndrewChicken).* State: one enemy Drifter on a full gun build is carrying; the rest of their team
deals spirit damage. Reasoning: the team's average does not matter when one player decides the fights. Buy:
Metal Skin, and the step he says his team missed, Cursed Relic on the Drifter from a pick or support hero.

*Example (Cac2510, before leaving base).* State: the enemy is Venator, Paige, Yamato, Abrams, Kelvin, Mina.
Reasoning: two crowd-control heroes, several spirit-heavy kits, one big gun threat; with several forms of crowd
control he would sooner shorten all of them than cleanse one. Plan: Counterspell for the single-target
ultimates, debuff resist in place of Dispel Magic.

**A coach needs to see:** the enemy roster and kits; enemy items, including their cleanses, Cursed Relics and
resists; each enemy's souls and share of fight damage; the size and type of the hits that kill me, against each
item's threshold; my damage type against their resist; what removes or blocks the item I am considering.

---

## 9. Answering the enemy: who buys it, when, and how many

*Should this answer come from me, should it come now, and how many slots do answers get?*

**Who.** A slot is worth different things on different heroes.
- AndrewChicken: a carry buys only defensive counters, when needed to stay alive, then returns to damage; a pick
  hero carries one defensive and one offensive counter so the target they catch dies; a support fills its
  active slots with them; a tank can stack several defensive ones.
- GuyWitaMustache: roamers and supports hold counters best, because they are always near the players who
  matter. Midknight: a support's build revolves around the enemy composition.
- AShires: the carry keeps itself alive, and a teammate who is not in danger buys the item that switches the
  enemy carry off.
- Cursed Relic belongs on a pick or support hero (AndrewChicken, Nightlyy); AShires buys it himself only when
  nobody else will and one enemy is winning the game.

**Does a teammate already cover it?** Asked by Midknight, AShires, Cac2510, AndrewChicken and Nightlyy. The
files are specific about healing reduction: different sources multiply (two 40% sources make 64%, not 80%), and
the same item on two players does not stack, Healbane excepted. So a second, different anti-heal adds something
and a second copy of most of them adds nothing. Midknight says the same of aura items; our files cannot confirm
it for Heroic Aura. And say what you bought (Cac2510 tells his team he has Rebuttal; AShires tells his to buy
spirit resist).

**When.** The positions, each with its reason:
- Midknight: cheap offensive counters early, because they add kill pressure; defensive ones only when the lane
  cannot be played without them; and the first tier 3 or 4 is never a counter unless you are a support, because
  those are your biggest spikes.
- AndrewChicken: is there something I must pre-empt, a threat that kills me before my spike? Then it comes
  first, on top of a foundation. Can it wait until after the spike? Then it waits. At most one situational item
  before a major spike.
- GuyWitaMustache: roamers and supports buy as early as possible, before the enemy carries own Dispel Magic;
  carries buy right before the fight they know they must enter.
- HERESY gates by souls: bullet defence when a gun carry actually becomes a problem, Unstoppable late.
- Poshypop: price sets the time. A 1,600 or 3,200 answer can come early; a 6,400 answer comes after the damage
  core. AShires buys one defensive item of about 3,200 straight after his breakpoint item in most games.
- The fork: if the threat kills you, or decides fights, before your spike lands, buy the cheapest answer that
  works and then the spike. If you can reach the spike first, do. On a support or roamer, early is the default.

**How many.** About two (Midknight: two, never more than three; Poshypop: a little goes a long way; pot_dl: one
per threat). The exceptions are instructive. AShires, in a game where he would otherwise die, built three
defensive items in place of two damage items, on the ground that a dead hero deals no damage. Cac2510, focused
all game, built a full defensive line late, dealt little damage, could not be killed, and says it will not work
for everyone. Both turn on the same fact: if the enemy has made killing you their plan, surviving is your job
and somebody else is the damage.

**Where they disagree: anti-heal.** AndrewChicken says everyone should own some. Stated that broadly it
over-fires, and his own page keeps the condition, healing worth cutting. Cac2510 buys Healbane every game on one
hero and wants two or three on a team. Deathy buys it before rift fights, partly for its heal when a debuffed
enemy dies. AShires takes it toward his Vitality step because it also carries Spirit Power. Nightlyy buys it when
the enemy heals a lot. Nobody says how much healing is enough. Three questions settle it: is there healing that
decides fights, and on whom; does a teammate already apply a reduction, and which; which form does my damage
apply? Healbane works off any spirit damage (1,600; 35% less healing). Toxic Bullets works off bullets (3,200;
40%). Decay is a targeted cast (3,200; 55% on one hero). Spirit Burn needs 500 spirit damage on a target within
5 seconds (6,400; 70%). Siphon Bullets is not anti-heal. Dispel Magic removes all of them.

*Example (AndrewChicken, Seven).* State: one threat that calls for Dispel Magic and another that calls for Metal
Skin; his spike item is Escalating Exposure. Reasoning: one answer before the spike if it is truly needed, never
two. Buy: Dispel Magic, then Escalating Exposure, then the rest.

*Example (AShires).* State: an enemy gun carry is the problem and he is his team's main carry. Reasoning: his
slot keeps him alive; a teammate who is not being shot can afford the slot that stops the carry shooting. Buy:
Metal Skin on him, Disarming Hex on the teammate.

**A coach needs to see:** my role on this team; my teammates' items sorted by job (anti-heal, auras, shred,
lockdown, cleanse); who on my team is being focused; my next spike and how far off it is; which enemies own a
cleanse.

---

## 10. Slots and what to sell

*I am out of room. What goes?*

**The limit.** Nine slots, plus one for each enemy Walker destroyed, up to twelve. An item sells for half its
price (all of it if you have not left the shop), and selling removes its souls from the category's spending
count. Midknight's rule of thumb is no more than three empty slots after about 22 minutes unless you are
stomping; from then on a purchase is also a decision about what leaves.

**What to sell first.** The answers line up:
- flat, non-scaling early items first; utility and multipliers never (Midknight);
- the item whose effect you no longer use, and any item whose job an upgrade now covers (AShires: a late
  full-spirit Lash does not shoot, so the reload and fire-rate item goes);
- early components, then the item whose job has passed (Cac2510);
- the weakest item, never the one that carries the build (pot_dl).

**Selling to afford.** Nightlyy's point is that sitting on souls because you are full is the worse mistake: sell
a 1,600 item and a 6,400 item needs 5,600 in hand. If a fight is coming and you need the item for it, sell
something cheap. He leaves out the cost the files add, that the sold item stops counting toward its category.
AShires does plan for it: he keeps enough spent in Vitality that selling one 1,600 item still leaves 4,800 there.

**Upgrades for a full inventory.** Some upgrades are worth buying only when there is no free slot, because they
add stats without taking one (Midknight on Point Blank, AShires on Boundless Spirit).

**Late, long games.** Nightlyy: when everyone is rich a fifth damage item is worth little, and what decides the
game is whether you are locked down and killed in one go, so immunity and survival come before more damage. He
is describing lower-rank games that run very long.

*Example (AShires, about 50,000 souls).* State: full slots; he sold Extra Charge. Reasoning, in hindsight: at 40
minutes a second grapple is worth more than the flat damage Quicksilver Reload adds to Flog. Should have sold:
Quicksilver Reload.

*Example (pot_dl).* State: the Celeste student sells Greater Expansion to fit a second bullet item. Reasoning:
wrong twice. The only gun threat was already answered, and Greater Expansion (30% ability range) is the item
that makes every one of her abilities reach more people. Should have sold: the cheap shield item.

**A coach needs to see:** my items and free slots; enemy Walkers destroyed; for each owned item its price, its
category and whether selling it drops a spending step; which owned effects I am still using; the clock.

---

## 11. Buying when you cannot see everything

*What do I do about the thing I do not know?*

Every method above assumes the player knows things a snapshot of the game does not show: whether an ultimate is
down, whether the team is about to walk to Mid Boss, whether teammates will group. A human coach looking over a
shoulder does not know them either. What a good one does about it is the method of this chapter.

1. **Sort what you know from what you are assuming,** and say which is which.
2. **If the choice does not turn on the unknown, drop it.** Most unknowns do not change the buy.
3. **If it does, and the player can answer in a word, ask.** One question, the one that splits the options: "Is
   Mid Boss up?" "What killed you the last two times?"
4. **If you cannot ask, give the fork.** Two branches, each with its buy and its reason. The player knows which
   branch they are in.
5. **Do not guess, and do not hedge.** A guess fills the gap with the typical game ("Mid Boss is probably soon").
   A hedge spreads the advice across every case until it says nothing. Both hide the one thing the player
   needed, which is what the choice hinges on.

Four examples, built from the reasoning in the earlier chapters.

**Is their ultimate down?** Poshypop's longest window is an enemy without an ultimate, and no scoreboard shows
it. *If their Haze has just used Bullet Dance, buy the damage item and fight her while it is down. If it is up,
Metal Skin's five seconds cover it and the damage item waits.* The player knows; they watched it happen.

**Is Mid Boss about to be fought?** The clock says it could be; only the player knows whether the team is going.
*If your team is walking to the pit now, spend everything on what helps in a short, close fight, and take the
full stop for the one ultimate that would ruin it (Poshypop, GuyWitaMustache). If Mid Boss just died or nobody is
going, nothing is contested for a few minutes, so save toward the bigger item.* It is the cheapest question in
the game to ask.

**Does the team fight together?** Several answers only work in company: a team aura, a healing active, a disarm
bought by the player who is not being shot. *If your team groups for rifts, the aura reaches five people and is
worth your slot (HERESY). If they are spread across the map, buy for the fights you will actually be in, which
are your own: the item that wins your side lane or keeps you alive in it.* Poshypop's advice for a team that is
behind (the poor farm, the rich fight) rests on the same unknown.

**What is actually killing me?** Death panels are often missing or minutes old. *If it is one hero's big spirit
hits, Spellbreaker; if it is steady spirit damage from several of them, Witchmail or plain spirit resist; if one
fed carry is shooting you down, the gun-carry fork in chapter 8* (pot_dl, WhichWireDL). Where the answer depends
on the player's own hands, say that too: Indomitable if you will not see the stun coming, Unstoppable if you
will (AShires); Counterspell only if you do parry.

The same rule covers the arithmetic. A coach that computes should say what its numbers cannot see: where people
stand, what teammates will do, value that goes to someone else, timing it was not shown. Midknight's warning in
chapter 5 is about exactly the reasoner who trusts what it can count.

**A coach needs to see:** which facts in this request were not read or are old (missing death panels, unread
enemy souls, the age of each reading), and for each, whether the top two options differ on it.

---

## 12. Afterwards: did it pay?

*Was that item worth its slot, and was the build on time?*

Only two of the eleven make this part of the method, and it is the part that corrects the rest. pot_dl reviews
actives after the game: a Counterspell that parried nothing might as well have been damage, and an item has to
be used the way it pays (a hero holding Fortitude, which regenerates 2.25% of maximum health a second after 10
seconds without damage, should almost never walk to base to heal). WhichWireDL reviews the build against the
clock: souls per minute against what the build costs, lane deaths (many means the defensive items belong
earlier), awkward gaps between purchases, whether you felt strong when it mattered. He plays a build at least
three times before judging it, and keeps a bad build apart from a badly played game. AShires gives one case of
acting on it: his gun-spike items dealt about 3,000 damage across a whole game, so he dropped them.

**A coach needs to see:** the match record: purchase times, souls per minute, deaths with their causes, and
per-item use and damage where the record has it.

---

## What the eleven do not cover

Said plainly, so that silence is not read as agreement.

- **Thresholds.** None of them says how many souls make "behind", how rich makes "fed", or how much healing is
  worth an item. The 20% landmark in chapter 3 is a fact about the catch-up rules, not their advice.
- **The secured-souls rule.** All of them say to spend the bag; none states that unsecured souls are spent last.
- **What selling costs in spending steps.** Only AShires plans around it.
- **Supports and tanks.** Most of the reasoning comes from carries and spirit damage heroes. Support buying
  appears only in outline (Midknight's exception, the role sorting, HERESY on Knockdown).
- **Solo queue.** Much of it assumes a team that groups, calls spikes and plays objectives on time. Poshypop,
  AShires and Cac2510 say or show that they are describing organised or high-rank games.
- **Changing damage type mid-game.** Nightlyy and AShires mention it; nobody gives a method for when a pivot is
  worth the lost spending steps.
- **Flex slots as a reason to take a Walker, the Broker's corrupted items, and ability points against item
  timing** (Poshypop and WhichWireDL touch the last): none of the eleven treats these as buying decisions.
- **The current patch.** Several core method videos predate 2026-11-26. The method was meant to outlast patches;
  the item verdicts were not.
- **A current professional player** explaining his own purchases. The coaches among the eleven speak as coaches.

---

## Who these people are

Level is what each person says about himself unless marked. None of it is confirmed by anyone else in our
sources. The last column counts the videos used, before and after the 2026-11-26 patch.

| name | what is known | videos (before / after) |
|---|---|---|
| Poshypop | by his own description a former pro carry player, later coach of a professional team (he names Cloud9); says he was rank 1 in North America several times. Much of his material is coaching ordinary-rank students | 15 (11 / 4) |
| Midknight | a coach by his own account: once top 500, then coach of professional teams, now coaching matchmaking players. His current rank is not established | 7 (4 / 3) |
| AShires | says top 50, rank 1 on Lash and on Ivy. Calls his method high-rank specific and not always right | 6 (5 / 1; the core video is after) |
| Deathy | says rank 1 Lash in North America several times, Eternus 2 to 3; a coached player's title repeats it | 4 (1 / 2; one undated) |
| HERESY | says top 100 since early access, and a paid coach; no team is named | 4 (2 / 2) |
| Cac2510 | says rank 1 Apollo in Oceania. Nearly all his reasoning is about that one hero | 4 (3 / 1) |
| pot_dl | says top 500 in North America. Two coaching sessions with lower-ranked students | 2 (2 / 0) |
| GuyWitaMustache | **level unknown.** A rank appears only in his own video title | 1 (1 / 0) |
| AndrewChicken | **level unknown.** A large guide channel that states no rank and addresses newer players | 4 (2 / 2) |
| Nightlyy | **level unknown.** A small channel | 1 (0 / 1) |
| WhichWireDL | **level unknown.** Says about 900 hours and over 100 builds, which is experience, not level | 1 (0 / 1) |

Seven who claim a high level or a coaching role, none confirmed; four whose level we do not know. The book
weighs their reasoning by whether its mechanics hold in the files, not by these claims.

---

## Appendix: typical answers (a lookup to compare against, not the method)

**Read this label first.** These are the specific "against X, buy Y" statements the eleven repeat. They are
collected so that a reasoned answer can be compared with what people commonly say, and a difference noticed and
explained. They are not how to decide. Each has a condition, and outside it the line is wrong. "(pre)" marks a
statement recorded before the 2026-11-26 patch; unmarked names are after it.

- **Enemies who need a movement ability to engage or escape → Slowing Hex.** Midknight (pre), AShires (pre),
  GuyWitaMustache (pre), AndrewChicken (pre), Nightlyy, Poshypop. Reason: it silences movement abilities and
  items for 3.5 seconds, or forces a cleanse. Check: the item text holds; which abilities count as
  movement-based is not in our files; Dispel Magic removes it. Condition: three or four enemies affected, or
  the affected one is the problem.
- **Damage over time and stacking debuffs → Dispel Magic.** HERESY (pre), AndrewChicken (pre), Nightlyy,
  Midknight against a fed Infernus (pre), AShires when debuffs and slows are what hurts him, Cac2510 against
  anti-heal on a hero who lives on healing (pre). Check: non-ultimate effects only; not while stunned; the
  cooldown is 52 seconds since the patch, longer than the older advice assumed. Condition: several sources, or
  a hero crippled by slows (HERESY: one Infernus is not enough; AShires (pre) buys it against any Infernus).
- **A hook, sleep or stun they need to kill you → Reactive Barrier, then Indomitable.** Midknight (pre),
  AndrewChicken (pre), AShires (pre). Check: Reactive Barrier triggers on stun, chain, immobilise, sleep and
  silence. Abrams' Shoulder Charge stuns only when it drives you into a wall; whether Bebop's hook triggers it
  is not in our files. Condition: reliable crowd control that is not an ultimate (Midknight).
- **Several lockdowns, close fights, or a channel you must finish → Unstoppable.** AShires, HERESY (pre),
  AndrewChicken (pre), GuyWitaMustache (pre), Nightlyy, WhichWireDL. Check: immune to stun, silence, sleep, root
  and disarm for 5.5 seconds; must be pressed first; whether it stops pulls and lifts is open in our files.
- **A fight-deciding single-target ultimate → Counterspell.** HERESY (pre), GuyWitaMustache (pre), AndrewChicken
  (pre), Cac2510 (pre), Nightlyy. Disputed by pot_dl (pre), and for particular heroes by AShires and Deathy.
  See chapter 8.
- **A gun hero in your lane → Rusted Barrel or Battle Vest.** Rusted Barrel: Midknight, Deathy, AndrewChicken
  (pre); 32% less fire rate and 8% less bullet resist on the target for 5 seconds in every 16, enough for a
  short trade. Battle Vest: Deathy; 18% bullet resist (about 220 effective health per 1,000 against bullets)
  plus regeneration, and damage if you shoot too. HERESY values it in lane for another reason, troopers hitting
  heroes harder since the patch. Condition: the lane really is shooting you.
- **A melee hero in your lane → Rebuttal.** Midknight, AndrewChicken (pre), Cac2510 (pre), AShires (pre). Check:
  800 souls, 18% melee resist, and a parry that heals and gives 30% more damage for 6 seconds. Condition: you
  land parries.
- **One fed gun carry → Metal Skin, Plated Armor, Spirit Resilience or Disarming Hex.** Four answers to four
  readings of the problem; see the fork in chapter 8.
- **Many enemies on gun builds → Heroic Aura.** Deathy. Check: 17% bullet resist to allies within 35 metres,
  plus a fire-rate active. Condition: their items show it, and no teammate already holds one.
- **Burst spirit → Spellbreaker; many medium spirit hits → Witchmail.** AShires, pot_dl (pre), WhichWireDL,
  AndrewChicken against Paradox (pre), Poshypop against one bomb-heavy enemy after the damage core; Midknight:
  early only when ahead. Check: thresholds of 175 and 75; Spellbreaker also carries 25% debuff resist.
  Condition: their hits clear the threshold.
- **A mostly spirit enemy team → Spirit Resilience.** GuyWitaMustache (pre), Cac2510 (pre), AndrewChicken (pre),
  AShires (pre), HERESY as a default (pre). Check: 30% spirit resist for 3,200, more below half health, which
  is more resist than the 6,400 spirit items carry. Condition: count the spirit heroes; high-health heroes gain
  most.
- **Flyers → Knockdown or Phantom Strike.** GuyWitaMustache (pre), AndrewChicken (pre; Phantom Strike against
  Vindicta, whose builds carry a cleanse), Nightlyy, HERESY (pre; Knockdown only on a support with follow-up),
  Deathy on Calico when no teammate can reach the flyer (pre). Check: Knockdown stuns 2 seconds after the cast,
  longer on airborne targets; Phantom Strike grounds and disarms.
- **Tanks and resist stackers → shred; several tanks → Siphon Bullets.** Shred: Midknight, WhichWireDL,
  Cac2510, Nightlyy; the arithmetic holds (chapter 8). Siphon Bullets: AShires, Nightlyy, AndrewChicken against
  one very high-health hero (pre). It steals maximum health and is not anti-heal.
- **Enemy healing → anti-heal in the form your damage applies.** AndrewChicken (pre; for everyone, which is too
  broad as stated), Cac2510, Deathy, AShires, Nightlyy. See chapter 9.
- **One enemy far ahead of everyone → Cursed Relic, from a pick or support hero.** AndrewChicken (pre),
  Nightlyy, HERESY (when behind), AShires only as a last resort. Check: 3.25 seconds of silence, disarm and no
  items at 20 metres, a 55-second cooldown, and 25% less damage from you while it lasts. Condition: the team
  follows up.
- **Behind, with a rich enemy carry → Slowing Hex and Cursed Relic; to contest rifts → Healing Nova, Heroic
  Aura.** HERESY. Check: the respawn penalty on the rich holds; the comeback bonus exists in the files without
  a formula we could establish.
- **About to fight at Mid Boss → the full stop for the ultimate that would wreck the pit, plus area damage.**
  Poshypop, GuyWitaMustache (pre), HERESY (pre). Their picture of that fight is not something our files
  describe.
- **Several Cursed Relics on their team → a passive bullet resist in place of Metal Skin.** Poshypop (pre).
  Check: Cursed Relic removes non-ultimate buffs; Metal Skin is a timed active.
- **Several stuns → debuff resist, not Dispel Magic.** Cac2510. Check: Dispel Magic cannot be used while
  stunned; how debuff resist from two items combines, and whether it shortens stuns, is open in our files.
- **An ultimate debuff on an ally → Divine Barrier.** GuyWitaMustache (pre), AndrewChicken (pre), AShires.
  Check: it removes non-stun debuffs, ultimate ones included, which Dispel Magic does not.
- **Enemy has Metal Skin → Armor Piercer does not help.** Deathy. Check: one ignores bullet resist, the other
  is immunity to bullets; no file states the interaction directly.
- **Lane sustain.** Poshypop (pre): health items into a lane that dives you, regeneration into a lane that
  pokes. WhichWireDL: first buy matched to your damage (Restorative Shot for gun, Melee Lifesteal for melee,
  Mystic Regeneration for spirit). HERESY: Healing Rite over Extra Regen, because it keeps working while you
  clear a camp. Check: Healing Rite (300 health over 20 seconds) is cancelled only by damage from enemy players
  or objectives; but most of Extra Regen is plain health regeneration that also keeps ticking, so the gap is
  smaller than he says.
