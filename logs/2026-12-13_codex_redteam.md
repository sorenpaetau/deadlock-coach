# Red team working notes · 2026-12-13

## Scope and clean inputs

Read AGENTS.md, prompts/codex_break_ontology.md, ontology/structured/README.md and ontology/COMPARISON.md with Get-Content -Encoding UTF8. Ran gh issue view 2 --repo sorenpaetau/deadlock-coach --json title,body,comments,state,url. Initial sandbox GitHub DNS failed. The authorized network retry returned issue 2, open, no comments. git ls-remote origin refs/heads/main and git rev-parse HEAD both gave c713fabc7aabd8690be759f883e0fcce58396ae7. Git status already included another worker's uncommitted edits in ability_effects.py and match_facts.py. Use committed cards and JSON only. No rebuild in the working tree.

Local data/deadlock-data/data/version.txt shows 6913, git -C data/deadlock-data rev-parse HEAD gives 531e70c8c3df5c6d14a82a58421f5273c6daac3a. Sample drawn once with Python, before opening either effect script in this audit. Fresh readers derive the two samples separately, record them here before inspecting model output and then reconcile. The integrating session has prior project history. The brief and project comparison provide some earlier examples.

```python
import json, random
from pathlib import Path
p = Path("data/deadlock-data/data/json")
def read(k):
    return json.loads((p / (k + "-data.json")).read_text(encoding="utf8"))
h = sorted(k for k,v in read("hero").items() if v.get("IsSelectable") and not v.get("IsDisabled")
           and v.get("Name") not in ("TargetDummy","Generic Person"))
i = sorted(k for k,v in read("item").items() if v.get("Cost") and v.get("Name") and not v.get("StreetBrawl")
           and not v.get("IsDisabled") and v.get("Tier") in (1,2,3,4))
g = random.Random(20261213)
print(g.sample(h, 15), g.sample(i, 40))
```

45 eligible hero kits, 156 eligible items. The local sample command took under a second. No live wiki requests. Game evidence is the dump and existing wiki notes. Sections below are interleaved by reader.

## Heroes · blind read starts at 20:03 Pacific

Read AGENTS, the brief, structured README and COMPARISON via Get-Content -Raw -Encoding UTF8. Used the Python draw above (hero draw comes first) with `@' … '@ | python -B -X utf8 -` from the root. No current generated cards, JSON or effect scripts consulted at this stage. Existing examples in README and COMPARISON include Haze and Infernus. Checked the shape of hero-data, ability-data and ability-cards with keys() and the first Haze slot. Paths below are relative to data/deadlock-data/data.

## Item sample, source pass

Read AGENTS.md, the red-team brief, structured README and COMPARISON. Kept prior examples in those required docs separate from primary evidence. Used the first Python block above with `H,I=g.sample(h,15),g.sample(i,40)` as its last line. Ran `python -B -X utf8 -` from the repo root via a PowerShell here-string. The first key was `upgrade_absorbing_armor`, last `upgrade_targeted_silence`. Next, inspect the cards, item data and English entries by key, before inspecting generated data. Base normal shop only. Keep variant deltas separate.

### Cold team setup

Read AGENTS.md, prompts/codex_break_ontology.md, ontology/structured/README.md, ontology/COMPARISON.md. Ran `git diff --name-only c713fabc7aabd8690be759f883e0fcce58396ae7 -- ontology/structured/ ontology/mechanics prompts/codex_break_ontology.md AGENTS.md ontology/COMPARISON.md coach`. Only ability_effects.py differed, excluded from review. `git -C data/deadlock-data rev-parse HEAD` = 531e70c8c3df5c6d14a82a58421f5273c6daac3a, clean. First read of team_cards before opening raw entries, query implementation or other cards. Taking a frontline pair, sustain support and three damage threats.

### Cold read, before any source check

`python -B -X utf8 -c "from ontology.structured import query; print(query.team_cards('Abrams,Dynamo,Kelvin,Vindicta,Infernus,Pocket'))"` (~1 s). Taking the perspective of a self-healing carry getting engaged on with allies nearby. I'd lean toward anti-heal for a long fight against Aurora and Shelter plus Abrams's regen, or spirit protection for the burn and Affliction if I'm dying early. Save protection before Singularity. I'd initially count Napalm's 16% for eight seconds as a team-wide way to burst me down, read T3 Affliction as shutting off my healing entirely, estimate an ally caught beside Dynamo cannot benefit from his Quantum escape, and read Assassinate's +6 as a self weapon buff of unclear timing. I'd be tempted to discount Shoulder Charge's 0.3 s stun and treat the 0.6 s Beam slows as minor. I would not know who benefits from T2 Napalm's lifesteal, whether Crow ticks once or repeatedly at 2.2%, or whether Barrage's 6% stacks. Need tiers, uptime/refresh, exact trigger, ally coverage, which effects can be cleansed and when, actual builds, incoming damage, budget, teammates' anti-heal coverage and whether fights last long enough. These are testable impressions, not facts.

### Item expectations 1–20, before querying

Inspected each `json/item-cards.json[k]` (including Info blocks and Other), `json/item-data.json[k]` and all `localizations/english.json` keys equal to k or starting with k + "_". Printed in batches of 10 via Python stdin, about 0.6 s per batch. Use the sample order above. SP denotes spirit power, CD cooldown, s seconds, HP health, OOC out of combat. Unshown or ambiguous spare fields are not assumed live.

1. Witchmail gives 22% spirit resist and 14 SP. Enemy spirit hits with threshold 75 cut a random ability CD by 4s, 1s proc CD.
2. Blood Tribute has 8% innate debuff resist, 8% spirit resist, 4 OOC regen. Toggle spends 50 HP/s for 35% fire rate, 35% debuff resist and +2 m/s.
3. Extended Magazine gives 30% ammo and 8% weapon damage.
4. Focus Lens gives 10% fire rate. Target one enemy hero at 25m, 40s CD. Silence 4.5s, apply 35% of all damage dealt during silence when it ends. −9% spirit resist for 12s, −30 SP (timer attribution unclear).
5. Mystic Slow gives 50 HP, 0.75 sprint. Spirit damage slows enemies 24% and cuts ground dash 12% for 2s.
6. Stamina Mastery gives 2 stamina, 18% stamina CD reduction and 23% air movement. Allows one extra air jump or dash before landing.
7. Arctic Blast gives 10% spirit resist. 24s CD, blast grows 2–16m in 0.6s, 175 + 0.6975 SP damage, freeze 1s then slow 48% for 4s and halt stamina regen during slow.
8. Spirit Lifesteal gives 15% against heroes, 90 HP, 8 SP. Separate 3 nonhero tooltip field, not a verified engine rate.
9. Hunter's Aura gives 100 HP, 0.75 sprint. In 15m enemies lose 10% bullet resist and 15% fire rate, both doubled with just one enemy hero nearby.
10. Superior Cooldown gives 4 OOC regen and reduces ability CDs 20%.
11. Rusted Barrel gives 60 HP, 0.5 sprint. One hero at 32m loses 32% fire rate and 8% bullet resist for 5s, 16s CD.
12. Alchemical Fire gives 10 SP. 30s CD, flask creates 10m zone for 5s, 45 + 0.2 SP spirit DPS rising by 7 + 0.04 SP toward 95 + 0.4 SP, ticks 0.5s, bullet resist −7 − 0.055 SP. Half effect against nonheroes.
13. Rapid Rounds gives 9% fire rate.
14. Bullet Resist Shredder gives 9% bullet resist and 9% weapon damage. Spirit damage reduces enemy bullet resist 10% for 8s.
15. Enchanter's Emblem gives 18% spirit resist, 2 OOC regen. Only above 65% HP, +15 SP and 5% CD reduction.
16. Point Blank gives 75 HP and 30% melee resist. Within 15m, +50% weapon damage and bullets slow enemy heroes 20% for 2.5s.
17. Disarming Hex gives 75 HP, 0.75 sprint. One hero at 32m disarmed with −13% bullet resist, 4.25s, 16s CD.
18. Cold Front gives 6% spirit resist. 25s CD, 2–10m in 0.6s, 95 + 0.465 SP damage, 48% slow for 4s.
19. Spirit Strike on hero melee adds 40 + 0.372 SP spirit damage and cuts spirit resist 6% for 6s. Heavy 8s CD, light doubles it.
20. Mercurial Magnum gives 20% ammo and 7 SP. Imbued ability charges 14s, gains 60 + 0.16 SP spirit damage, 22% fire rate and 100% reload on use. Bullets get spirit damage (20 + 0.38 SP field) until next reload. Separate 12s buff and 15s CD fields.

### Hero expectations, slots 1–4 · first five

For each draw `h` and `j in '1234'`, looked up `d = json/ability-cards.json[h][j]`, `a = json/ability-data.json[d["Key"]]`, printed nonempty fields incl. Value/Scale and state masks, recursively collected DescKey in d and each of d["Upgrades"] in order, printed localizations/english.json[key] with tags stripped. Checked Info*.Main.Props / Alt against base values including zeroes, then searched for unused _desc keys under each ability prefix. Five heroes per batch takes under 1 s per read. Prefix hero_ on the hero id below. All keys in slot order. T1–3 denote deltas or unlocks. A bare unused string is weak evidence (e.g. smoke_bomb_t1_desc mentions cooldown but the live card only changes sprint).

- **haze** (`ability_`). 1 sleep_dagger sleeps 2.75s, wakes after damage (minimum 0.2, delay 0.1 + 0.002 SP), keeps invis, no channel interruption. Wake shred 10%/6s T1, +1s and 15 Fixation T2, T3 slow 40%/3s on wake, dash field 45 vs text 40. 2 smoke_bomb invis 8s + 0.1 SP, fades 1.5s, spotted 18m, attack ends, item use OK. Sprint field 0 then +7 T1, two charges T2, non-ult purge and 50% bullet lifesteal 5s T3. 3 stacking_damage +0.2 bullet/stack vs same target, 1/3 on body/head, 40 cap 6s. T1 every 20 gives 40 + 0.8 SP and 12% slow 2s. T2 +40/+5s. T3 +0.11 and weapon scaling. 4 bullet_flurry one target/shot, infinite clip mask, 16m, +7 damage, +25% rate, 30% evasion. T1 +7, T2 +10 rate/+3 speed, T3 +40 evasion.
- **krill** (`ability_`). 1 intimidate area damage heals self ×1.3 hero or ×0.35 otherwise. T3 stacking debuff +15% only for caster 16s. 2 burrow underground 5s +5 speed reduced by hero damage, 60 bullet/30 spirit resist, emergence toss 1s, spin 1.5s slows 8%/0.3s. T2 +4s/+2m. 3 throw_sand frontal disarm 2.5s, T2 movement/dash −28%, T3 +1.5s. 4 ult_combo single 2.4s channeled stun, +50 max HP (power scaling) permanently on death during/within 3s after. T1 100% lifesteal, T2 50 bullet resist, T3 +0.7s.
- **yamato** (`citadel_ability_`). 1 power_slash 1.4s charge with earlier 30/50% damage, 60 bullet resist field, T1 slow 32%/3s. 2 flying_strike self to enemy, 1.2 melee hit and 40% slow 2.5s on arrival, T2 +35 SP 6s, T3 alt ally grapple. 3 healing_slash frontal 30% rate slow 4s, self heal 55 + 1.035871 SP on hero hit, T1 +30% melee 4s on hit, T2 +6% max HP heal. 4 infinity_slash 1.5s invincible transform then refresh and 60% faster abilities, status immunity, 30% both resists for 5s, hero kills heal 15% max HP and extend 2s. T1 +7 damage, T2 +4 speed, T3 +3s/+30 resists.
- **shiv** (`citadel_ability_shiv_`). 1 dagger refreshing stack bleed 10 + 0.13 SP DPS per stack 5s, full rage enables 4% current HP impact plus scaling and 28% slow. T1 +2s, T3 stronger bleed and scaling. 2 dash 6% stacking spirit shred 14s, full rage delayed echo damage, T3 +4 shred and cooldown refunds (2s/hero, 1s/nonhero up to 8). 3 defer_damage 25% spread over 6s, 30% of pool cleared on activation, full rage increases deferral by 15, T2 clear +40, T3 defer +15. 4 killing_blow first hero, 200 spirit or execute below 18%, kill allows 12s recast, miss all heroes +30% cooldown, damage fills rage, full grants +8% damage. T1 +2 speed in rage, T2 +16% damage in rage, T3 +8 threshold.
- **priest** (`ability_priest_`). 1 flashbang weapon blast, burn emits area pure damage (10 DPS + scaling, 4.5m), −30% healing/regen for 3.5s. T2 +1s/+1.5m, T3 −20 more and charges. 2 knockback weapon hit push, wall within 7m stuns 0.6s plus weapon bonus, T2 +0.4s, T3 wall stun blesses next heavy melee (5s buff). 3 beartrap arms 0.5s, first victim immobilized 1.25s, revealed 6s, T2 +1s immobilize, T3 +30% damage from caster to revealed. 4 weaponswap 3 stakes, final blessed (+pure and 8% execute), T1 +1.2 speed, T2 +65 bonus damage, T3 all blessed.

### Item expectations 21–40, before querying

Same method. I filtered out −1 sentinel values in Other and checked that this only affected AbilityCooldownBetweenCharge and ChannelMoveSpeed. No network or game client.

21. Recharging Rush gives 20% ammo and 10% weapon damage. Deal 200 weapon damage in 3.5s to replenish one charge on each charged ability, 25s CD.
22. Stalker reduces footstep sound 50% and gives 50 HP. Weapon damage at 8m wounds for 5s with 17 spirit DPS, −6% bullet resist and wall reveal, grants self 1.5 m/s, 6s CD.
23. Close Quarters gives 20% melee resist and 20% weapon damage within 15m.
24. Sprint Boots gives 2 sprint and 2 OOC regen.
25. Active Reload gives 20% ammo. Timed reload press finishes reload and grants 25% fire rate, 16% bullet lifesteal, +0.75 m/s for 7s, 12s CD.
26. Boundless Spirit gives 15% SP and 30 flat SP, 75 HP, 4 OOC regen.
27. Cultist Sacrifice gives 2 OOC regen and 30% each NPC weapon damage and NPC bullet resist. Consume an enemy NPC at 7m for 170% bonus souls and 160s of weapon damage (10 + 0.8 × power_increase), HP (50 + 4 × power_increase), range +12%, 270s CD. Other mentions +12% radius and +1 charge.
28. Hollow Point gives 4.5 OOC regen and 125 HP. Above 65% HP gain 35% weapon damage and bullets reduce bullet resist 10% for 8s.
29. Mystic Expansion grants 20% range and radius to the imbued ability.
30. Sharpshooter gives 18% range, 25% zoom, 60% bullet speed, 10% weapon damage, 1 sprint, −0.7 movement. Extra 60% weapon damage beyond 15m.
31. Mystic Regeneration gives 50 HP. Spirit damage against heroes gives 4 regen for 7s, stacks across distinct heroes.
32. Lightning Scroll gives 50 HP, 0.75 sprint and Mystic Slow effects (24% slow and −12% ground dash for 2s). Ultimate damage triggers a stun of 0.75s and 150 + 0.35 SP bonus spirit damage after 3s, once per target per ultimate.
33. High-Velocity Rounds gives 45% bullet speed and 8% weapon damage.
34. Extra Spirit gives 10 SP.
35. Burst Fire gives 50 slide scale and 10% fire rate. Bullet hit on hero grants 32% fire rate, +1.25 m/s for 4.5s, 9s CD.
36. Echo Shard gives 5% spirit and bullet resist. Reset imbued non-ultimate, CD is 30s plus that ability's CD.
37. Ethereal Shift grants 4s immediate invulnerability, then +20 SP, 30% spirit resist, +3 m/s for 5s, 37s CD.
38. Berserker gives 8% bullet resist. Sustained damage taken grants 7% weapon damage per 120 damage, 10 stack cap, 10s duration field.
39. Refresher resets all ability CDs and restores all charges, 300s CD, 0.6s cast delay field. Two resists appear in Other only.
40. Silence Wave gives 90 HP, expanding 40m projectile, 3s silence without interrupting channels plus 75 + 0.7 SP impact damage. CD 42s, 30s on miss.

### Hero expectations · middle five

- **vampirebat** (`ability_vampirebat_`). 1 steallife up to six, spirit +6% missing health, heal 25 + 0.3 SP per kill, execute only nonheroes below 60 HP, aim to float. T2 +30 heal, T3 +7% missing HP and heal scaling. 2 batblink untargetable movement 0.65s with one recast in 4s, T1 on cast +25% rate 8s and eight bullets, T3 +1 recast. 3 lovebites 4 + 0.09 SP per bullet, buildup bursts for 45 + 1.5 SP, 10s cooldown per target. T1 on proc slow 24% 3s, T2 stronger hits, T3 cooldown −5s and +25% rate 5s on proc. 4 batswarm 75 bats at 30/s, 4.6 + 0.094 SP per hit silences 1.25s, each Love Bites hero proc permanently +2 bats up to 50 extra. T3 +0.5% current HP per hit.
- **orion** (`ability_`). 1 charged_shot piercing, can hold, T1 +1 charge, T3 ricochets once and improves scaling. 2 power_jump glide 4s, 5 multishot +3 weapon while airborne, T1 +3 and weapon hits slow 24% 1.5s, T3 +30% each bullet/spirit lifesteal and bullet evasion while airborne. 3 immobilize_trap 2s to arm, curse 2.25s interrupts, silences, disarms and mutes, 24% slow. Charged Shot detonates early with increased radius (30). T2 15 bullet shred 10s, T3 +1s curse. 4 guided_arrow controllable after 1.5s, impact 12m area stun 0.75s, permanent +8 SP/hero kill, T3 executes after hit below 22%.
- **viscous** (`viscous_`). 1 goo_grenade bounces, repeat damage 50%, 38%, 26%, puddles last 10s, enemies on them slowed 28%, self/allies slide faster (60). T3 +1 bounce. 2 restorative_goo self or ally, damage protection +40 regen with SP scaling 3s but no new actions, early breakout. T1 enables post-exit +2.5 speed/30 stamina recovery 8s per PostCubeBuff flag, T2 +25 regen/+1s, T3 non-ult purge. 3 telepunch knocks everyone up 0.6s, friendly air control, enemies can parry, melee hit slows 24% 3s, T2 60% lifesteal, T3 heavy melee. 4 goo_bowling_ball 11s self 35% resists, impact stun 0.5s, wall bounce + double jump, T2 +20 resists, T3 +7s/+0.3s stun.
- **chrono** (`citadel_ability_chrono_`). 1 pulse_grenade every 0.8s expands 1m, 20% time slow 0.2s and stacking 4% amp for Paradox only 8s, T3 +4 and +1.6s field. 2 time_wall halts enemy bullets/projectiles (0.5s time stop), 64% move slow on touch, friendly bullets ×2 speed/+30 damage, T2 silence 2.3s/+35% damage, T3 3 charges total. 3 kinetic_carbine weapon-scaled spirit hit and time stop 0.25–0.4s with charge, +25 speed (SP scales), T1 +0.4 max stop, T3 +2s hold. 4 swap with enemy hero, T1 barrier 200 + 1.5 SP 8s, T3 all within 7m and +10% max HP damage.
- **astro** (`ability_`). 1 explosive_barrel delayed or shot/melee/chain, 0.4s knockup and stacking 13.3333 DPS burn 3s. T2 +1 charge, T3 higher burn. 2 bounce_pad launches any hero, nearby explosion on landing once/person/pad, T2 +4 speed self/allies 4s on landing, T3 0.7s stomp stun. 3 crackshot headshot cooldown, fading 40% slow 2s and bonus hit, no falloff, excludes objectives, NPC cooldown −50%. T1 +20 slow, T2 −6 bullet resist 5s, T3 refunds on headshots. 4 gravity_lasso pull/stun 2.25s, Bounce Pad +1.25s, T2 +0.75s.

### Hero expectations · final five

- **wraith** (`citadel_ability_`). 1 card_toss weapon damage generates random suit, joker all suits. Spade +60 damage, diamond both resists −7 for 5s, club 24% slow 3s, heart heal 45 + 0.5 SP (half nonhero). T1 +2 charges, T2 damage, T3 suits stronger and joker chance up. 2 projectmind teleport after 1s, T2 300 + 1.7 SP barrier 5s. 3 wraith_rapidfire +20% rate and 2 + 0.045 SP per bullet 5s, T2 +10 rate/+3s, T3 unlimited ammo and scaling. 4 psychic_lift first lift (Stunned mask, LiftDuration 2, channel 1.25) then slam (32% slow and stamina/movement ability and movement item lock 2.25s), T3 +1.5s debuff/+6m throw and cast.
- **fencer** (`ability_fencer_`). 1 throwblade backward leap + 24% slow 4s, T1 +25% rate and bullet speed 8s, T2 player hit restores 1 stamina and air limits, T3 recast within 4s. 2 riposte deflect ability/melee, success invulnerability 0.3s and optional counter against that hero, knockback +50% slow and stamina lock 2s. Bullets reflect without triggering counter. T2 +1.25s, T3 75% bullet/spirit/melee lifesteal only vs that target 13s. 3 lunge up to three, perfect window 0.25s from 0.525, T1 perfect hero hit heals 35 + 1.3 SP, T2 60% bullet resist during lunge. 4 ultimate slow motion denies action and healing 1.8s (hero ModNoCleanse), caster invulnerable and enemy takes 70% less damage, delayed damage +60% at half HP threshold, T3 BonusDamagePercent +60 (ignored string, no reliable claim of % max HP).
- **inferno** (`ability_`). 1 incendiary_projectile 28% slow 4s, +16% damage from caster 8s. T2 20% lifesteal, T3 +17% amp and −33% heal/regen. 2 flame_dash self 50% slow resistance during 3s dash, 4s ground trail 30 + 0.7 SP DPS and 1s aura linger. T2 +1s trail/+20 DPS, T3 two charges. 3 afterburn weapon buildup 8.1/15.4 crit, burns 14 + 0.66 SP DPS, abilities refresh 3s base and bullets extend 0.5/1s crit to cap. T1 +16 DPS, T2 victim −35% spirit damage dealt, T3 +3s cap. 4 fire_bomb uninterruptible after cast, 3.25s delay before 12m stun 1.25s, T2 explosion lifesteal 100%, T3 +10m/+0.9s.
- **unicorn** (`ability_unicorn_`). 1 radiantblast cone 40 + 0.47 SP upfront, 8s + 0.05 SP mark enables 15 + 0.34 SP on attack by Celeste and 18% spirit lifesteal, T1 +15 and T3 +22 damage with scaling. 2 prismaticguard 100 + 0.8 SP barrier 4s, if destroyed deals 50% barrier and silences 1.75s in 14m. T1 +3.5 move, T2 +70 and scaling, T3 +0.75s silence and enables ult bounce. 3 luminousstrike delayed 1.4s, hero hit gives self +6% spirit damage per stack up to 6 for 30s. T3 +5 and +9 rate per stack. 4 dazzlingorb −28% move and −22 dash distance 1.5s per impact, bounces up to 8 in 15m, seeks heroes first, lingers up to 3.25s. T1 −14 more both, T3 +6 bounces.
- **tengu** (`citadel_ability_`). 1 tengu_urn area 4s, 40 + 0.55 SP DPS, slows 28%, T3 1.6s immobilize after 2s inside. 2 tangotether requires line of sight, 1 ally, half bonuses unconnected. 12s +10 rate/+15 bullet lifesteal (SP scaling), replicated healing 35 with power scaling, no shooting speed penalty. T1 +2 speed, T2 +8 rate and lifesteal, T3 always active. 3 tengu_stone_form impervious, 0.75s stun nearby on slam, 6% self max HP heal, T1 +6, T2 +0.75s. 4 tengu_airlift while lifted ally cannot attack and deals −20%, caster also has shooting/melee disabled mask, drop deals damage and both +20% damage 8s afterward. Ally use −30% cooldown, recent damage briefly disables use. T1 slow 32% 3s, T2 barrier 300 + 0.7 SP both on end, T3 silence 3s and scaling.

Finished reading all 60 slots and their three upgrade entries before model inspection. Confirmed unused `ability_fencer_riposte_attack_desc` reinforces a conditional counter. Did not infer in-game behavior solely from unused modifier names.

## Rule and answer audit

At c713fab I read ontology/mechanics/wiki_lookups.md §§1, 5, 7, 8, 12, rules.json, wiki_facts.json and query.py (_threat through interaction). Repeated tests with this in-memory harness from the repo root so parallel edits to generated files cannot move the test. Python stdin via PowerShell, approximately 1 s per invocation.

```python
from pathlib import Path
import subprocess,json,re,collections,types
rev="c713fab"
root="ontology/structured/"
def blob(f): return subprocess.check_output(["git","show",rev+":"+root+f]).decode("utf8")
def game(f):return json.loads(Path("data/deadlock-data/data/"+f+".json").read_text(encoding="utf8"))
L=game("localizations/english"); I,A,IC,AC=[game("json/"+k) for k in ("item-data","ability-data","item-cards","ability-cards")]
def clean(s):return re.sub(r'\s+',' ',re.sub(r'<.*?>','',s)).strip()
q=types.ModuleType('query'); q.__file__=str(Path(root+"query.py").absolute())
from unittest.mock import patch
with patch.object(Path,"read_text",lambda path,*args,**kwargs:blob(path.name)):
 exec(compile(blob('query.py'),q.__file__,'exec'),q.__dict__)
E=q.entities;R=q.relations;B=q.rules;W=json.loads(blob("wiki_facts.json"))['rows'];F=q.applications

for b in B:
    key=re.search(r'english.json#(\w+)',b['src'])
    print(b['id'], b['q'], b['except'], clean(L.get(key[1],'')) if key else b['src'])
for w in W:
    if 'rule' not in w or not w.get('o') or w.get('exception'): continue
    sid=w['o']
    matches=[f['o'] for f in F if f['s']==sid and q._threat(f)
             for mode,b,n,e in q._answers_ex(f['o'],sid)
             if b.get('id')==w['rule'] and mode=='confirmed (wiki)']
    if not matches: print(w['s'],sid,w.get('effect'),w.get('at_tier'))
for src in ["Knockdown","Static Charge","Sticky Bomb","Flame Dash","Hunter's Aura","Cursed Relic"]:
    print(q.interaction("Dispel Magic",src))
print(q.answers_for_hero("Seven"))
```

The positive lookup fails to surface a wiki-confirmed Dispel row for Siphon Life, Sticky Bomb, Grapple Arm, Bashdown, Chimera Mk1, Light Eater, Flame Dash, Stone Form, Life Drain, Bookwyrm, Luggage Cart and Knockdown. This tests whether the confirmation can be reached, not whether every part is removable. In particular Siphon Life and Flame Dash have periodic_damage rows filtered as events. Grapple Arm's wiki T1 qualifier does not match the tier on its slow. Knockdown's only effect is the stun. Static Charge has a separate removable fuse, a useful control. Compared Shadow Transformation vs Affliction and Unstoppable vs Cursed Relic. A rule that covers a status cannot tell us whether the user is free to press the item. Next, compare hand rows to the raw fields and displayed labels.

## Cold team and calculator

Before checking any sources the six-card read and assumptions were recorded above under “Cold read”. Build 6913 at `c713fabc7aabd8690be759f883e0fcce58396ae7`. `git diff --name-only c713fabc7aabd8690be759f883e0fcce58396ae7 -- calc` empty. All commands here from repo root, Python via `python -B -X utf8`. Typical Python invocation took 0.5–1 s. No network or regeneration. The raw files below are relative to data/deadlock-data/data and model JSON to ontology/structured.

For all 24 abilities, used the following in a PowerShell here-string piped to `python -B -X utf8 -`, selecting Info*.Main.Props/Alt, all upgrades and matching description keys. Then joined entity IDs to the applies/blocks/reduces rows, opened ability-data for timers and conditions and read wiki_lookups.md §§1, 2, 4–7, 12. Used `query.ability(name)` for each disputed compact line.

```python
import json, pathlib
D = pathlib.Path('data/deadlock-data/data')
load = lambda f: json.loads((D/f).read_text(encoding='utf-8-sig'))
A, B = load('json/ability-cards.json'), load('json/ability-data.json')
L = load('localizations/english.json')
R = json.load(open('ontology/structured/relations.json',encoding='utf8'))
for h in ('hero_atlas','hero_dynamo','hero_inferno','hero_kelvin','hero_hornet','hero_synth'):
    for i in '1234':
        c=A[h][i]
        print(h,i,c)
        print({k:v for k,v in L.items() if k.startswith(c['Key']+'_') and 'desc' in k})
for r in R:
    if r['s'].split('_',1)[0] in ['ability:'+s for s in ('abrams','dynamo','infernus','vindicta','pocket','kelvin')]:
        print(r)
```

### Compact cards versus the sources

| Model and observation | Evidence and decision | Verdict and confidence |
|---|---|---|
| relations.json `ability:vindicta_assassinate` → `effect:weapon_damage`, unit “weapon damage”, magnitude 6. Also `ability:drifter_bloodscent` 3 in the same unit, checked after the team. | english.json `WeaponDamageBonusPerKill_postfix` and `WeaponDmgPerIsolationKill_postfix` both specify %. ability-cards.json hero_hornet.4.Info1 and hero_drifter.3.Info2 give 6 and 3. Verdict is 6% per hero killing blow with Assassinate, 3% per nearby isolated hero death respectively. Assassinate T3 shows +4% in the full upgrade line, contradicting the implied flat unit on the base effect. Keep these distinct from flat weapon bonuses. | **false**, high for unit versus localization, actual game damage untested |
| entities.json `ability:vindicta_assassinate` summary ends at scope charge. team_cards shows cooldown 55 and one self buff. | english.json `citadel_ability_hornet_snipe_desc` gives bonus below 50% target HP. ability-data.json `citadel_ability_hornet_snipe.LowHealthEnemyThresholdPct` = 50, LowHealthEnemyDamageBonus = 90 + 2.3 SP maximum, AbilityCharges = 2, AbilityCooldownBetweenCharge = 2.5. Full query.ability shows charges and scaling but no threshold. Do not plan on 55 s safety after one shot or estimate low-HP survival from this compact card. | **missing**, high |
| query.py `_compact` strips relations.json q.condition. Napalm `ability:infernus_napalm` says 16% amp on enemy for 8 s, T2 self lifesteal 20%. Barrage `ability:pocket_barrage` says 6% amp for 15 s. | ability-data.json `ability_incendiary_projectile.IncomingDamagePercentFromCaster`, wiki_lookups §7 and english.json `synth_barrage_desc` confirm caster-only and against coated targets for Infernus, and stacking hero hits for Pocket (ability-cards.json hero_synth.1.AmpPercentPerStack). Full rows are right. A teammate's 500 damage does not get a free 80 from Napalm. | **misleading** compact, **fine** in relations, high |
| entities.json and relations.json `ability:dynamo_quantum_entanglement` represent only self, no alt-cast transport. | english.json `citadel_ability_void_sphere_desc` explicitly brings nearby allies. ability-data.json `citadel_ability_void_sphere.AllyDistance` = 13 and BehaviourBits includes BehaviorAllowAltCast. Expect an ally rescue in range. Do not infer passengers get every T3 benefit. | **missing**, high |
| `ability:dynamo_rejuvenating_aurora` retains “channel 5s” alongside T3 healing in team_cards. | ability-cards.json hero_dynamo.3.Upgrades.1–2 and english.json `citadel_ability_nikuman_t3_desc` add 1 s and reduce cooldown 20 s at T2, set NoChannel = 1 at T3 with full move and ability use. Full card preserves it. Do not buy a channel interrupt solely for T3 Aurora. | **misleading** compact, high |
| `ability:abrams_shoulder_charge` 0.3 s stun, `ability:kelvin_arctic_beam` 0.6 s slows. | hero_atlas.2.Upgrades.1.StunDuration +0.8 and english.json `citadel_ability_bull_charge_t2_desc` give 1.1 s wall stun at T2. ability-data.json `ability_icebeam` has 5 s beam, 0.1 TickRate, MaxSlowTime 2.5, SlowDuration 0.6. A 0.6 s slow is not the total potential exposure. The full cards restore the T2 stun and sustained-beam condition. | **misleading** compact, high for fields, medium for exact beam refresh |
| relations.json `ability:vindicta_crow_familiar` 2.2% current HP bleed for 5 s without cadence. | ability-data.json `citadel_ability_hornet_sting.TickRate` = 1 s. The exact count depends on first/last tick timing. Add interval to the effect. | **missing**, high |
| relations.json `ability:pocket_enchanter_s_satchel` T3 fire rate slow 40%, `ability:kelvin_arctic_beam` T1 +25 points in full upgrade. | ability-cards.json hero_synth.3.Upgrades.2.FireRateSlow = 40, hero_kelvin.3.Upgrades.0.MaxFireRateSlowPercent = 25. english.json synth_pulse_t3_desc and ability_icebeam_t1_desc give 32% and 20% respectively. Fields agree with ability-data. Show conflict, no demonstrated in-game winner. | **misleading** if taken as settled, high on conflict |
| `ability:pocket_affliction` T3 blocks healing, nonlethal DoT with no item procs. `ability:infernus_afterburn` T2 enemy spirit damage reduced 35%. | ability-cards.json hero_synth.4.Upgrades.2.DisableHealing = 1, english.json `synth_affliction_desc`, hero_inferno.3.Upgrades.1.OutgoingTechDamagePercent = −35, wiki_lookups §§5,7. T3 block ignores incoming-heal amp. Debuff resist affects burn duration, not build-up. | **fine**, high |

### Calculator probes in progress

Read calc/README.md, calc/deadlock_calc.py and formulas.md (assumptions being tested). Scanned `collections.Counter(n for n,v,nd in metric_rows(compute(d,h,[],20,tiers=(3,3,3,3))))` for each `h in d.heroes`, `d=Data(DEFAULT_DATA,DEFAULT_API)` from calc.deadlock_calc. The Doorman alone duplicated labels among the 45 heroes checked. Reproduced the error at T2. Also compared Abrams T1 defence to hero and ability data. Detailed arithmetic follows.

### Item comparison method, after expectations

`git diff --name-only c713fabc7aabd8690be759f883e0fcce58396ae7 -- ontology/structured` showed only ability_effects.py, build.py and item_effects.py in the workspace differing from that revision. Did not run a rebuild. Asserted equality of query.py and the three generated inputs with `git show` before each batch. Source clone `531e70c8c3df5c6d14a82a58421f5273c6daac3a`, build 6913. Reproduce after the sampling block with H,I assigned as above.

```python
import subprocess
from ontology.structured import query as q
rev = "c713fabc7aabd8690be759f883e0fcce58396ae7"
for file in ("entities.json", "relations.json", "rules.json", "query.py"):
    path = "ontology/structured/" + file
    assert Path(path).read_text(encoding="utf8") == subprocess.check_output(
        ["git", "show", rev + ":" + path]).decode("utf8")
raw = read("item")
cards = json.loads((p / "item-cards.json").read_text(encoding="utf8"))
loc = json.loads((p.parent / "localizations/english.json").read_text(encoding="utf8"))
for n,k in enumerate(I,1):
    s = q._find(cards[k]["Name"], "item")
    print(n, k, s, q.item_card(s), q.item_card(s,True), q.entities[s]["props"])
    print([r for r in q.relations + q.rules if r["s"] == s])
    for group,b in cards[k].items():
        if group.startswith("Info"):
            for f in b["Main"] + b["Alt"]:
                key = f.get("LocTokenOverride", f["Key"])
                print(f, loc.get(key+"_label"), loc.get(key+"_postfix"))
```

Batches 1–12, 13–26, 27–40 each took <1s. Checked the shared English labels and postfixes separately. This caught the wrong unit in #20, ambiguous from item-specific prose alone. Checked `query._compact`, `_card` and `_compact_card` to distinguish what is lost rendering from what is absent in JSON. A follow-up scan looking up all item ids inside the loop over relations took >15s. Precomputing the set once took under 1s. Cost, slot, tier, activation, base CD and both directions of normal-shop component links agreed for all 40. Checked against raw Cost/Tier/Slot/Activation/AbilityCooldown and Components (Armor maps to vitality, Tech to spirit). Eight sampled cards have scaling entries in their displayed Info fields (#7, 12, 18, 19, 20, 27, 32, 40). None of the 40 has a `scales_with` edge. Nine compact cards contain only purchase metadata (#3, 6, 10, 13, 24, 26, 30, 33, 34). These counts describe this draw only.

### Hero comparison starts after expectations

20:05–20:06 Pacific. Ran `git diff --name-only c713fabc7aabd8690be759f883e0fcce58396ae7 -- ontology/structured/` twice. Only ability_effects.py, item_effects.py and build.py differed, none used by query.py. Confirmed query.load reads entities, relations and rules directly. In Python -B -X utf8, printed `query.hero_card(ac[h]['Name'], compact=flag)` for both flags, filtered repeated citations and scaling lines from full output after Haze, inspected scales separately and read matching entities/relations using their source path. Each batch under 1s. This is a card and effect comparison. Wiki claims, animation timings, live behavior and leveling order were not tested.

Apollo prompted a second check of `ac['hero_fencer']['4']['Headers']['DashRange']`, Shiv's Info1, and English DashRange_label and _postfix. Generic strings literally give Time Window and s. Both ability-specific Type and Scale identify a distance, confirmed by the Shiv upgrade text. Riposte's ParryWindow name and generic label both specifically say invulnerability duration.

## Item sample discrepancies

One row per draw. **M** means `ontology/structured/entities.json` and outgoing `relations.json`, plus the two Blood Tribute rules where noted. **F** and **C** mean `ontology/structured/query.py:item_card` full and compact. All ids in column one have the prefix `item:`. In column two, prepend `upgrade_` to the key and look it up in `json/item-cards.json` and `json/item-data.json`. Fields name card entries by Key. `desc`, `hint`, etc. mean the same key plus that suffix in `localizations/english.json`. Each scope states which side lost information. High confidence except where marked medium. A missing entry means the files supply a material fact that this view omits. None of these omissions by itself proves the schema cannot hold it.

The compact renderer drops ordinary stat properties, components, targeting range and qualifiers such as condition, part and ability scope. A few survive separately in an active summary or redundant effect line. The table flags the consequences for the purchase. Routine property values for every row appear in the source pass above. `TargetTypes` and `AbilityCastDelay` also go unrepresented on these full item cards. The latter is 0.1s for #4, 11, 17 and 40, 0.2s for #12 and 0.6s for #39. No tests of actual cast timing, wiki interactions, variants or stacking in the game.

| Draw / model id | Game key and evidence | Verdict, scope and finding | Confidence |
|---|---|---|---|
| 1 witchmail | absorbing_armor Info2, desc | **Missing, M/F/C.** The 1s CD has no corresponding proc. Missing 75 enemy spirit damage threshold and 4s off a random ability per qualifying hit. | High |
| 2 blood_tribute | blood_tribute Info1/2, desc | **Missing, M/F.** +2 m/s toggle benefit is absent. C mentions speed without its amount. **Misleading, C.** Two unlabeled debuff resist entries hide which costs 50 HP/s. F and rules.json `rule:blood_tribute_resist` and `rule:blood_tribute_active_resist` distinguish 8% innate and 35% toggled. | High |
| 3 extended_magazine | clip_size Info1 | **Fine, F. Missing, C.** Only a shop header in C. Both +30% ammo and +8% weapon damage are in F. | High |
| 4 focus_lens | focus_lens Info2, desc, TargetTypes | **Fine, F** on separate 4.5s silence and 12s resist reduction. No unambiguous timer for −30 SP. **Missing, C.** Unspecified portion instead of 35% of damage on expiry, no 25m range. Neither view identifies hero-only targeting. | High |
| 5 mystic_slow | magic_slow Info2, desc | **Fine, F. Misleading, C.** No spirit-damage trigger for either 2s penalty. The field is GroundDashReductionPercent. The shared English label says dash distance. | High |
| 6 stamina_mastery | superior_stamina Info1/2, passive | **Missing, M/F/C.** One extra air jump or dash before landing, separate from the +2 stamina and increased air distance. C has only the shop header. | High |
| 7 arctic_blast | arctic_blast Info2, Other, desc | **Missing, M/F/C.** Damage 175 + 0.6975 SP and 2–16m expansion over 0.6s. F gets freeze → slow → regen lock during slow right. C loses when the lock applies. | High |
| 8 spirit_lifesteal | health_stealing_magic Info1, Other.NonHeroAbilityLifestealTooltipOnly | **Misleading, M/F/C.** 15% is the hero field. The nonhero tooltip field says 3%. No nonhero qualification on 15%. Do not treat a tooltip-only field as proof of the actual heal. | Medium |
| 9 hunter_s_aura | bullet_armor_reduction_aura Info2, SingleTargetPlayerMultiplier, desc | **Fine, F. Misleading, C.** Omits the 15m radius and doubling from 15/10% to 30/20% fire-rate slow and bullet resist shred when only one hero is nearby. | High |
| 10 superior_cooldown | cooldown_reduction Info2.CooldownReduction, desc | **Missing, M/F/C.** 20% ability CD reduction. F lists 4 OOC regen and recipe links. C is a shop header. | High |
| 11 rusted_barrel | withering_whip Info2, TargetTypes | **Fine, F** on 32% fire-rate slow and 8% shred for 5s. **Missing, C** 32m range. Both cards just say enemy for an enemy hero target. | High |
| 12 alchemical_fire | thermal_detonator Info2, Other, desc | **Missing, M/F/C.** F correctly calls 45 DPS increasing but lacks +0.2 SP, growth field 7 + 0.04 SP, cap 95 + 0.4 SP, 0.5s tick, 10m zone, 50% reduction vs nonheroes and −0.055 SP scaling on −7% bullet resist. C loses the zone restriction on shred in its effect line. | High |
| 13 rapid_rounds | rapid_rounds Info1 | **Fine, F. Missing, C.** Header only, no 9% fire rate. | High |
| 14 bullet_resist_shredder | bullet_resist_shredder Info1/2, desc | **Fine, F. Misleading, C.** Loses spirit damage as the trigger for 10% shred over 8s. | High |
| 15 enchanter_s_emblem | magic_shield LifeThreshold, Info2, desc | **Fine, F. Misleading, C.** +15 SP and 5% CD reduction appear unconditional. Both require above 65% HP. | High |
| 16 point_blank | close_quarter_combat Info2, desc, TargetTypes | **Missing, M/F/C.** +50% weapon damage at close range. F has the slow on bullets within 15m but generic enemy target. C omits the hit and distance condition. | High |
| 17 disarming_hex | greater_withering_whip Info2, TargetTypes | **Fine, F** on disarm and 13% shred for 4.25s. **Missing, C** 32m range. Neither says hero-only. | High |
| 18 cold_front | cold_front Info2, Other, desc | **Missing, M/F/C.** Damage 95 + 0.465 SP, 2–10m expansion over 0.6s. 48% slow for 4s is right. | High |
| 19 spirit_strike | acolytes_glove Info1, LightMeleeCooldownMult, desc | **Missing, M/F/C.** Extra 40 + 0.372 SP spirit damage. **Misleading, C.** Shows 8s CD without hero melee requirement and doubled CD for light melee. F has both. | High |
| 20 mercurial_magnum | ethereal_bullets Info2.Main[0], desc, English `BulletsBonusMagicDamage_label` and `BulletsBonusMagicDamage_postfix` | **False, M/F/C.** Bullet bonus `applies effect:spirit_damage` has unit `damage` and reads "20 damage". The field is 20 **percent of base bullet damage**, with spirit coefficient 0.38. Separate charged ability damage starts at 60 with coefficient 0.16. **Missing, M/F/C.** Both scalings, charge-up 14s and 100% reload. C also loses the distinction between the charged hit and bullets until reload. The raw 12s BuffDuration alone does not settle which buff ends then. | High |
| 21 recharging_rush | rechargingbullets Info2, desc | **Fine, F. Misleading, C.** "Charge restore" loses the requirement of 200 weapon damage over 3.5s and one charge to each charged ability. | High |
| 22 stalker | weapon_backstabber Info2, Other.TickRate, desc | **Missing, M/F/C.** +1.5 m/s to the attacker and 0.5s damage tick. C also omits 8m weapon hit trigger and through-wall reveal. F gets those enemy effects right. | High |
| 23 close_quarters | close_range Info2, desc | **Missing, M/F/C.** Only 20% melee resistance survives. The 20% weapon damage within 15m is missing. | High |
| 24 sprint_boots | sprint_booster Info1 | **Fine, F. Missing, C.** Header only, no +2 sprint or +2 OOC regen. | High |
| 25 active_reload | active_reload Info2, desc | **Missing, M/F/C.** Instant completion on the timed reload press and +0.75 m/s for 7s. C also omits the timing condition for fire rate and bullet lifesteal. | High |
| 26 boundless_spirit | boundless_spirit Info1 | **Fine, F. Missing, C.** Header only, omits the distinction between +15% and +30 flat SP and the other stats. | High |
| 27 cultist_sacrifice | non_player_bonus_sacrifice Info1/2, Other, TargetTypes, desc | **Missing, M/F/C.** No 30% weapon damage and 30% bullet resist vs NPCs or details of the 160s buff (10 weapon damage with 0.8 power_increase scale, 50 HP with 4 scale, 12% range). Other also lists 12% radius and 1 charge, applicability unverified. C and entity summary preserve the NPC consumption for 170% bonus souls, lost from F. Generic NPC wording omits target list of enemy troopers, neutrals and enemy minions. | High on Info, medium on Other |
| 28 hollow_point | hollow_point Info2, LifeThreshold, desc | **Fine, F. Misleading, C.** Missing above-65%-HP condition on 35% weapon damage and bullet-triggered 10% shred for 8s. | High |
| 29 mystic_expansion | magic_reach Info1, TechRadiusMultiplier, IsImbue, desc | **Fine, F. Misleading, C.** +20% range and radius look global. F and both relations limit them to one imbued ability. | High |
| 30 sharpshooter | sharpshooter Info1/2, desc | **Missing, M/F/C.** F gives innate +10% weapon damage and the movement penalty but loses another +60% damage beyond 15m. C has only a shop header. | High |
| 31 mystic_regeneration | mystic_regeneration Info2, desc | **Fine, F. Misleading, C.** 4 HP/s for 7s loses the spirit hit on an enemy hero and stacking across different heroes. | High |
| 32 lightning_scroll | ultimate_burst Info1/2/3/4, Other, desc, hint, upgrade. Compare magic_slow Info2 | **Missing, M/F/C.** Ultimate damage proc also deals 150 + 0.35 SP. Inherited Mystic Slow and matching AbilityDuration and GroundDashReductionPercent support 2s slow and −12% dash distance omitted here. **Misleading, C.** Stun loses 3s delay and once per target per ultimate, slow loses separate spirit trigger. F has both triggers. | High on proc, medium on inherited fields |
| 33 high_velocity_rounds | high_velocity_mag Info1 | **Fine, F. Missing, C.** Header only, no +45% bullet speed or +8% weapon damage. | High |
| 34 extra_spirit | improved_spirit Info1 | **Fine, F. Missing, C.** Header only, no +10 SP. | High |
| 35 burst_fire | burst_fire Info2, desc | **Missing, M/F/C.** +1.25 m/s on proc for 4.5s. C drops hero bullet hit trigger and the distinction between innate 10% and triggered 32% fire rate. | High |
| 36 echo_shard | ability_power_shard Info2, active | **Fine, F/C.** Both preserve imbued non-ultimate only and additional CD on top of 30s. M encodes part of that scope in text. | High |
| 37 ethereal_shift | self_bubble Info1/2, desc, desc2 | **Fine, F/C.** Both convey 4s invulnerability followed by 5s of bonuses, via summary in C. Separate Other.FloatMoveSpeed 2.5m field absent, behavior unverified. | High on stages, medium on float |
| 38 berserker | berserker Info2, desc | **Fine, F. Misleading, C.** 7% for 10s loses per-120 damage taken and ten-stack cap. Both are text only in M, so C cannot print them via max_stacks. | High |
| 39 refresher | ability_refresher Info1, desc, Other | **Fine, F/C** on all abilities, all charges and 300s CD. **Missing, M/F/C.** 0.6s cast delay field coexists with InstantCast. Two resist fields in Other alone are insufficient to promise innate resistance. | High on files, medium on interpretation |
| 40 silence_wave | targeted_silence Info2, Other, desc | **Missing, M/F/C.** 75 + 0.7 SP impact damage, 30s on miss alongside 42s normal CD and projectile growth (initial width 5m, +0.15m/m). **Misleading, C.** Omits the explicit no-interrupt clause for channeling abilities. F preserves it and the 40m range. C and entity summary preserve that this is an expanding projectile, absent from F. | High |

The highest-value controls are #28–29 and #36–37. Full cards and relation qualifiers can already express several of the missing compact conditions. Preserving those first would fix advice without having to infer any new game rule.

Hero numeric cross-check (20:07). The three-way comparison below matched all 60 bound keys, the numeric fields of the 180 upgrades, and each published ability scaling tuple. The reverse difference exposed omissions such as Wraith's CardResourceGenPctScale. The numeric comparison alone missed conflicting units and dropped Multiply flags. I printed those separately via `[t for u in e['upgrades'] for t in u['changes'] if t.get('unit')]` and checked raw upgrades whose Scale includes Multiply.

```python
from ontology.structured import query as q
# ac, ab, heroes = ability-cards, ability-data, hero-data JSON. sample = first draw above.
for h in sample:
    for j in '1234':
        d = ac[h][j]
        assert d['Key'] == heroes[h]['BoundAbilities'][j]['Key']
        e = next(v for v in q.entities.values() if v['type']=='ability' and
                 v['src']==f'json/ability-cards.json#{h}.{j}')
        for raw, u in zip(d['Upgrades'], e['upgrades'], strict=True):
            assert {t['field']:t['delta'] for t in u['changes']} == {
                k:(v['Value'] if isinstance(v,dict) else v)
                for k,v in raw.items() if k!='DescKey'}
        scales = {(k,s['Type'],v['Value'],s['Value']) for k,v in ab[d['Key']].items()
                  if isinstance(v,dict) and 'Scale' in v
                  for s in (v['Scale'] if isinstance(v['Scale'],list) else [v['Scale']])
                  if s['Value']!=0}
        seen = {(r['q']['field'],r['o'][5:],r['q']['base'],r['q']['coefficient'])
                for r in q.relations if r['s']==e['id'] and r['p']=='scales_with'}
        print(e['id'], scales-seen, seen-scales)
```

### Calculator results and tier scaling

All cases below use `python -B -X utf8 calc/deadlock_calc.py` followed by the listed arguments. At level 21 the script gives 13,800 earned souls, 20 boons. Source paths for arithmetic are json/hero-data.json, json/ability-cards.json, json/item-cards.json, json/item-investment-data.json#ItemInvestments, plus wiki_lookups §§2,4,6. Initial lookup of `['Spirit']` at investment file root raised KeyError. Inspected keys and corrected to `['ItemInvestments']['Spirit']`. Table comparisons within a level isolate one purchase. No in-game tests.

**Multiplication in upgrades.** Scan run with the same A as above, followed by inspecting matching entities.json upgrade changes and ability-data.json Upgrades. `query.ability("Baba's Brew")` confirms the sign shown to a reader. Numeric results were calculated independently from the raw fields using Python arithmetic. Extra Spirit `upgrade_improved_spirit` adds 10 SP at 800 souls plus 7 investment, so 22→39 SP for a 1.1 SP/boon hero.

```python
for hero,kit in A.items():
    for slot in '1234':
        for tier,u in enumerate((kit.get(slot) or {}).get('Upgrades') or [],1):
            if 'Multiply' in str(u):
                print(hero,slot,tier,u)
```

Six T3 upgrades use Multiply. In entities.json the field changes hold a delta and possibly a coefficient. They do not retain the independent Multiply flags on Value and Scale. In calc/deadlock_calc.py `abilities`, the base is added and the coefficient added by default, even for explicit multiplication. This is distinct from the open question for upgrades without flags.

| Repro and model | Raw evidence and result | Verdict and confidence |
|---|---|---|
| `Baba --level 21 --tiers 0,0,3,0 --compare "Extra Spirit"`. entities.json `ability:baba_baba_s_brew` T3, query.ability prints DamagePerSecond +1.3333, CombatBarrier +1.3333, SilenceDuration +1.3333 and SpiritResistReduction +1.3333. Calculator shows 45.5→70.4 burn DPS (+24.9). | hero_baba.3.Info4 and Upgrades.2, ability-data.json ability_baba_hexing_brew.Upgrades.2, english.json ability_baba_hexing_brew_t3_desc (+33.33% effectiveness). All four fields use ×1.3333. Barrier and DPS also multiply their coefficients by 1.3333. Burn DPS = (12 + 0.13×SP) × 1.3333 = 19.813→22.759 (+2.947). The calculator estimates 8.44× the SP gain. The silence duration is 2.75×1.3333 ≈ 3.67 s, shred magnitude ≈20%. | **false**, high. **cannot express** independent multiply flags in this shape |
| `Apollo --level 21 --tiers 0,0,3,0 --compare "Extra Spirit"`. entities.json `ability:apollo_flawless_advance`, calculator Perfect Damage 189.4→235.3 (+45.9). | hero_fencer.3.Info2 and Upgrades.2.PerfectDamage, ability-data.json ability_fencer_lunge. Base 65 + 65, scaling 1.55 × 1.15 (only Scale.Multiply). 169.215→199.5175 (+30.3025). BaseDamage and MaxDamageBeforePerfect also multiply the scale. | **false**, high |
| `Lash --level 21 --tiers 3,0,0,0 --compare "Extra Spirit"`. entities.json `ability:lash_ground_strike` T3 gives delta 2.2. Calculator shows 7.7 + 0.08×SP, 9.5→10.8 damage per meter. | hero_lash.1.Info1 and Upgrades.2.StompDamagePerMeterPrimary, ability-data.json citadel_ability_lash_down_strike, english.json citadel_ability_lash_down_strike_t3_desc (+120%). Multiply the base 5.5×2.2 = 12.1. Adding the unflagged 0.04 scale to 0.04 gives 13.86→15.22. The secondary field also multiplies its base. | **false**, high on base, medium on unflagged scale |
| entities.json `ability:viscous_puddle_punch`, `ability:drifter_rend`, `ability:billy_bashdown`. No operation clearing old light melee scaling. | hero_viscous.3.Upgrades.2.Damage, hero_drifter.1.Upgrades.2.Damage, hero_punkgoat.1.Upgrades.2.MeleeDamage explicitly include Scale.Value = 0 and Scale.Multiply = true while switching to heavy melee. Previous light multipliers 0.6, 1.2 and 0.9 must be zeroed. Tier text helps a human. No melee simulation attempted. | **missing**, high |

**Other purchase checks.**

| Repro and model | Raw evidence and result | Verdict and confidence |
|---|---|---|
| `"The Doorman" --level 21 --tiers 0,0,0,2 --compare "Extra Health"`. calc/deadlock_calc.py metric_rows and print_compare around lines 647, 688. Reports a +61 (+24.7%) Hotel Guest damage gain, 247→308. With `--compare "Extra Spirit" --target-spirit-resist 20` reports 247→333.5 (+86.5) and 197.6→266.8 (+69.2) on the first line. | hero_doorman.4.Info1.Main.Props has two distinct keys both named Damage. `Damage` is 75 + 150 at T2 + 1×SP. `LateCheckoutDamage` is 125 + 150 + 1.5×SP. The dict keyed by display label replaces the former with the latter. Extra Health `upgrade_health` is 210 HP plus Vitality investment, no SP. Expected 247→247 and 308→308. Extra Spirit gives 247→264 (+17), 197.6→211.2 (+13.6) vs 20% resist. The second amount 308→333.5 is right. Replacing --compare with --items for Extra Spirit prints both correct values. Use ability slot + field key + target mode for comparisons and print the two titles. | **false**, high |
| `Abrams --level 21 --tiers 3,2,1,0 --compare "Extra Health" "Spirit Resilience"` and `Abrams --level 21 --tiers 3,2,0,0`. calc/deadlock_calc.py compute around line 500 gives 1,780 HP either way. | hero_atlas.MaxHealth = 760 and LevelScaling.MaxHealth = 51. hero_atlas.3.Upgrades.0.BonusMaxHealth = 200, correctly present in relations.json `ability:abrams_infernal_resilience`. T1 unitemized HP should be 760 + 20×51 + 200 = 1,980. Ignoring the bonus also understates the EHP from resists. Separate control, T3 Siphon Life hero_atlas.1 DPS = 44 + (0.6 + 0.12)×22 = 59.84 agrees under additive scaling. | **missing** passive HP, high. DPS **fine** under stated assumption |
| `Kelvin --level 21 --tiers 3,0,2,0 --items "Extra Spirit" "Mystic Vulnerability" "Spirit Resilience" --target-spirit-resist 30 --target-crit-reduction 55`. | hero_kelvin LevelScaling.TechPower 1.3, CritDamageBonusPercent −25. SP = 26 + 10 + 15 = 51. hero_kelvin.1 T3 Damage = 60 + 30 + (0.6+0.8)×51 = 161.4. With `upgrade_magic_vulnerability` −8 shred already active, 161.4×0.78 = 125.892. hero_kelvin.3 T2 DPS = 45 + 20 + (0.32+0.5)×51 = 106.82 or 83.32 after resist. Crit factor 1 + 0.65×0.75×0.45 = 1.219375. HP (830 + 20×63)×1.20 = 2,508. Spirit resist with `upgrade_tech_purge` above the conditional threshold = 1 − 0.875×0.92×0.70 = 43.65%. Static EHP ≈ 4,451. All agree at display precision. | **fine**, high for arithmetic under assumptions |
| `Infernus --level 21 --tiers 1,0,2,3 --items "Extra Spirit" --target-spirit-resist 20 --compare "Improved Spirit"` | `upgrade_soaring_spirit` costs 1,600 total, replaces `upgrade_improved_spirit`, costs 800 net and yields 22 + 18 + 11 = 51 SP from 39. hero_inferno.4 T3 (125+100 + (0.974938+0.4)×SP)×0.8 = 222.90→236.10. hero_inferno.3 T2 (14+16+0.66×SP)×0.8 = 44.59→50.93 DPS. All agree. | **fine**, high for arithmetic under assumptions |
| query.py `_upgrade_text` and `_upgrade_lines`, full `query.ability('Frost Grenade')` and `query.ability('Concussive Combustion')`. Print “HealAmount +0, Damage +0” or “Damage +0” alongside a generic scaling increase. | entities.json `ability:kelvin_frost_grenade` T3 stores nonzero scale changes to heal 0.9 and damage 0.8, `ability:infernus_concussive_combustion` T3 damage 0.4, all in matching raw upgrades. Even full cards omit these coefficients. Counted 86 nonzero upgrade scales over 63 ability IDs using `[(e['id'], c['scale']) for e in E if e['type']=='ability' for u in e.get('upgrades',[]) if u.get('text') for c in u['changes'] if c.get('scale',{}).get('coefficient')]`. This is the rendering path affected, not a count of errors. A few localized descriptions supply numbers on their own. | **missing**, high |

The control math uses the project’s additive default for unflagged scale changes. No determination of in-game rounding, active uptime or trigger ordering. No edits to generated files or source code.

## Sweep outside the draw

Used the harness above on c713fab, before inspecting the generator. Compared the emitted hand facts to their cited English strings, then checked suspicious values against the card fields. Printed by subject, compact tags alongside all unique source strings, in batches of 40 abilities / 50 items (about 1 s per batch). The sample readers cover their own kits separately. This sweep also includes rules, file and inferred rows, excludes wiki rows and skips innate shop stats in the text comparison. It can catch a bad number, a mistranslated label or an obvious missing gate. It cannot establish the truth of each engine interaction.

```python

maps={'localizations/english':L,'json/ability-data':A,'json/ability-cards':AC,'json/item-data':I,'json/item-cards':IC}
def lookup(s):
 t,ks=s.split('.json#')
 x=maps[t]
 for part in ks.split('.'):
  x=x[int(part) if isinstance(x,list) else part]
 return x.get('Value',x) if isinstance(x,dict) else x
def key(s):return re.split(r'[.#]',s)[-1]
def summ(s):
 return re.sub(r'\{g:.*?:\'(.*?)\'\}',r'\1',clean(s))
rows=[r for r in R+B if r['tag'] in ('text','file','inferred') and r['p'] in ('applies','removes','blocks','reduces')]
def tag(r):
 d=r['q']
 return (str(d.get('at_tier',''))+d.get('target','?')[0].upper()+('+' if d.get('also_self') or d.get('can_self_cast') else '')+ (r['p'][:2]+'/' if r['p']!='applies' else '') +r.get('o','effect:class')[7:]+('='+str(d['magnitude']) if 'magnitude' in d else '')+('@'+str(d['duration_s']) if 'duration_s' in d else '')+('~'+d['condition'] if 'condition' in d else ''))

import random
H=game("json/hero-data");g=random.Random(20261213)
h=g.sample(sorted(k for k,v in H.items() if v.get("IsSelectable") and not v.get("IsDisabled") and v.get("Name") not in ("TargetDummy","Generic Person")),15)
i=g.sample(sorted(k for k,v in I.items() if v.get("Cost") and v.get("Name") and not v.get("StreetBrawl") and not v.get("IsDisabled") and v.get("Tier") in (1,2,3,4)),40)
def raw(s):return E[s]["src"].split('#')[1].split('.')[0].split(' ')[0]
def display(what,lo=0,hi=300,skip=True):
 group=collections.defaultdict(list)
 for r in rows:
  if r['s'].startswith(what) and (not skip or raw(r['s']) not in h+i):
   if r['tag']=='file' and r['q'].get("part")=="innate":continue
   group[r['s']].append(r)
 for s,rs in sorted(group.items())[lo:hi]:
  keys=dict.fromkeys(k for r in rs for k in r["src"].split(" + ") if "english" in k)
  print(E[s]['name'],' '.join(tag(r) for r in rs),'|',' '.join(summ(lookup(k)) for k in keys))

for r in rows:
    d=r['q']
    for k in r['src'].split(' + '):
        v=lookup(k)
        if isinstance(v,(int,float)) and abs(v)==d.get('magnitude'):
            post=L.get(key(k)+'_postfix','')
            if post and ('%' in post)!=('%' in d.get('unit','')):
                print(r['s'],tag(r),key(k),post,d.get('unit'))
display('item')
display('ability')
```

Also tested q.magnitude, duration_s and chance_pct against absolute numeric values found by lookup for text rows. Every cited path resolved. The apparent mismatches were speed values stored as strings ending in m, Victor's 2 s stored as '2s' in hero_frank.1.Upgrades.0.SlowDuration and written in ability_frank_shocktarget2_t1_desc, and Plated Armor's chances cited via the whole item. Equal magnitudes and durations cause spurious postfix alerts, discarded. Real percent mismatches on Bloodscent, Assassinate, Essence Theft and Mercurial Magnum. Compared data vs conflicting upgrade prose for Pocket, Victor and McGinnis. Checked the list of Multiply flags by iterating q.slots, splitting E[k]['src'] after # for hero and slot, testing 'Multiply' in str(AC[hero][slot]['Upgrades']). A first attempt using all keys of AC failed on a non-kit entry with no slot 1. The selectable slots work.

## Calculator probes beyond the cold read

Ran the following on unchanged calc/deadlock_calc.py. Also ran the Baba and Doorman commands from the cold read, reproducing both. Typical execution time under 1 s.

```powershell
python -B -X utf8 calc/deadlock_calc.py "Lady Geist" --level 21 --tiers 3,0,0,0 --target-spirit-resist 40
python -B -X utf8 calc/deadlock_calc.py Haze --level 21 --items "Alchemical Fire" --target-bullet-resist 20
```

```python
import calc.deadlock_calc as C
D=C.Data("data/deadlock-data/data")

for k in D.heroes:
    for a in C.abilities(D,k,25,20,[3]*4,0.8):
        for r in a['damage']:
            if not re.search(r"amage|DPS",r['name']) or r["other_scaling"]:
                print(k,a["name"],r['key'],r['name'],r['value'],r['other_scaling'])
for k in D.shop:
    core,sh,li,nm=C.classify_item(D,k)
    if sh: print(k,sh)
print(C.resist_vs_shred([.4,.2],[-.25,-.2]))
```

Geist Toxic Mess Duration prints 6 vs target 3.6. The scanner also found Spirit grants in damage results. Alchemical Fire is the one listed shred field with a Spirit coefficient. Haze has 20 SP here and target resist prints 13%. The isolated resistance example yields 12%, as in the wiki notes. For answers also checked q.interaction on Indomitable / Singularity, Divine Barrier / Affliction, Cursed Relic / Glass Cannon, Spirit Resilience / Storm Cloud and Plated Armor / Light Eater. Used q.answers_for_effect_rows('melee damage'), q.answers_for_hero('Abrams') and q.answers_for_hero_rows('Celeste') to distinguish missing candidates from lost conditions.

While checking labels at 20:08, a probe of hero_vampirebat.4.Info2 raised KeyError. Rechecked Info1.Alt for BonusBatsPerProc. L ExecuteThreshold_postfix confirms percent for Venator. Wraith's SpadeDamageBonus also has % postfix despite type tech_damage. Treat 60 in the blind notes as the raw value.

## Hero sample discrepancies

The 15 drawn kits are in draw order. Each slot has a row or a control. Read the verdict at the stated scope. **C** is `ontology/structured/query.py hero_card(compact=True)`, **F** is the full card, **E** is `entities.json`, **R** is `relations.json` in the same directory. Prefix each first-column ID with `ability:`. **A** is `json/ability-data.json`, **D** is `json/ability-cards.json`, **L** is `localizations/english.json`. Each A key also locates the base tooltip in L by appending `_desc` unless a different key is given. Tier numbers use normal player-facing numbering, so T3 means `Upgrades.2`. Confidence concerns the comparison to the dump. A card omission does not by itself contradict an underlying relation.

In every kit C omits upgrade deltas, scales, most ranges and explicit conditions. F displays deltas but does not compute final tier values, omits the compact summaries, and can print a +0 delta where E actually has an increased coefficient. Below I call out the consequences for action, targeting, damage and survival. I did not treat every absent raw damage, movement or internal timing field as a defect.

### Haze, Mo & Krill and Yamato

| ID and scope | What the model gives | What the game files establish | Verdict, confidence |
|---|---|---|---|
| `haze_sleep_dagger` C vs R/F | 2.75s sleep, shred and two slows without their timing. R correctly flags conflicting dash numbers. | A `ability_sleep_dagger` and L base/T1/T3. No channel interrupt, keeps invisibility, penalties on wake. Minimum sleep 0.2s absent, 0.1s + 0.002 SP wake delay survives in scaling. Dash text 40 vs field 45. | C misleading, R conflict handling fine, high |
| `haze_smoke_bomb` C vs F | Summary promises sprint and drops detection range. T3 lifesteal 5s lacks its start. | D `hero_haze.2.Info1.Alt` has zero base InvisMoveSpeedMod despite base text, +7 T1, SpottedRadius 18m, 1.5s fade in Main. PostInvisBuffDuration differs from DispelOnUse. F correctly avoids invulnerability. | misleading, medium on lifesteal timing, high on fields |
| `haze_fixation` C | T1 12% slow and 40 spirit damage look like any shot. | L `ability_stacking_damage_t1_desc` every 20 stacks. R/F preserve that condition. D `hero_haze.3.Upgrades.0.ProcDamage.Scale` adds 0.8 SP, absent in F. | misleading, high |
| `haze_bullet_dance` R/F/C | Correct +7, 25% rate and 30% evasion. No hit limit. | A `ability_bullet_flurry.TargetsPerTick` 1. D `hero_haze.4.Info1` calls it targets hit per shot. BulletFlurryModifier also has InfiniteClip. | missing, high |
| `mo_krill_scorn` C vs R | T3 “damage amp → enemy 15%” looks like team benefit. Only 1.3× heal shown. | L `ability_intimidate_t3_desc` stacks for Mo & Krill alone. A `ability_intimidate.DamageHealMultNonHero` 0.35× vs 1.3× heroes. F has 0.35 as scaling only. | misleading, high |
| `mo_krill_burrow` C vs R | Armor, speed, knockup and slow without separate phases. | A `ability_burrow` and L base. Armor underground, reduced speed bonus after hero damage, toss/slow on emergence. SpinDuration 1.5s is separate from 0.3s SpinSlowDuration. R phases right. | C misleading, high |
| `mo_krill_sand_blast` R/F | 2.5s disarm, T2 movement and dash penalties, T3 duration upgrade. | A `ability_throw_sand.AbilityDuration` and D `hero_krill.3.Upgrades` match, frontal scope in C. | fine, high |
| `mo_krill_combo` R/C | Stun and damage during channel, no permanent gain. F has BonusHealthOnKill under scaling alone. | A `ability_ult_combo.BonusHealthOnKill` 50 + 2 per power increase. L base specifies permanent max HP if target dies during or within 3s afterward. | missing, high |
| `yamato_power_slash` R/C | 60% bullet resist has no phase. C mentions 1.4s charge, omits partial hits. | A `citadel_ability_power_slash.ShortChargeDamagePct` 30 and MediumChargeDamagePct 50. L base allows early release. BulletResist exists, its exact time window is unresolved. | missing, high on damage, medium on timing |
| `yamato_flying_slash` E/F | T3 “Gains 1 extra charge” beside “AbilityCharges +2”. C omits ally grapple. | D `hero_yamato.2.Upgrades.2` value 2. L `citadel_ability_flying_strike_t3_desc` one extra charge plus ally grapple. Treating the raw field as an additive change conflicts with the text. | misleading, high |
| `yamato_crimson_slash` C vs F | Base heal mentions hero requirement, T2 says only 6%. | L `citadel_ability_healing_slash_t2_desc` 6% max HP on hero hit. R/F have this and the T1 melee bonus on hit. | C missing denominator, high |
| `yamato_shadow_transformation` C vs R/F | 15% max HP heal appears unconditional. R correctly requires a hero kill, no extension shown. | A `citadel_ability_infinity_slash.ShadowFormDurationOnKill` 2s. L base ties both benefits to hero kills. Invulnerability only initially, refresh and +60% ability speed in C but absent from R. | misleading, high |

### Shiv, Venator and Mina

| ID and scope | What the model gives | What the game files establish | Verdict, confidence |
|---|---|---|---|
| `shiv_serrated_knives` C vs R | 28% slow beside every bleed. F has a current-HP scale line without impact condition. | L `citadel_ability_shiv_dagger_max_rage_desc` requires ultimate unlock and full rage for 4% current HP on impact and slow on bleeding targets. R slow condition is correct. | misleading, high |
| `shiv_slice_and_dice` E vs F | T2 DashRange labeled Time Window, unit s, delta 2. F includes the correct +2m text. | D `hero_shiv.2.Info1.Main.Props` DashRange has Type distance and Scale.Type range. L `citadel_ability_shiv_dash_t2_desc` says +2m, overrides generic L DashRange_postfix “s”. | false unit in E, high |
| `shiv_slice_and_dice` R/C | R stacking shred correct, C drops stacking, both omit the echo. | L `citadel_ability_shiv_dash_desc` stacking and `citadel_ability_shiv_dash_ult_desc` delayed second damage pass in full rage. No evidence here for doubling every debuff. | missing, high |
| `shiv_bloodletting` R/F/C | 25% deferred over 6s, F mentions partial clear and gives T2 +40 with no base. | A `citadel_ability_shiv_defer_damage.DeferClearPct` 30% of deferred pool cleared on activation. DamagePctDeferredMaxRage 15 extra per L `citadel_ability_shiv_defer_damage_max_rage_desc`. | missing, high |
| `shiv_killing_blow` R/F/C | Only 8% self amp in R. C lacks its full-rage condition and names a threshold without value. F has T3 +8 without base. | A `citadel_ability_shiv_killing_blow` EnemyHealthPercent 18, Damage 200, RecastWindow 12. L `_active_desc`, `_passive_desc`, `_passive_desc_footer` distinguish execution, kill recast, damage building rage and +30% cooldown for missing all heroes. | missing, high |
| `venator_consecrating_grenade` C vs R | 10 pure DPS alongside 30% healing reduction on enemy. | L `ability_priest_flashbang_desc` and A BurnRadius 4.5m, BurnDuration 3.5s. Nearby enemies take aura damage, the burning target suffers reduced healing. R separates them. Time exposed can vary. | C misleading, high |
| `venator_gutshot` R/C | Correct wall gate, 0.6s stun. F alone mentions T3 blessed heavy melee. | A `ability_priest_knockback.WallStunDistance` 7m, L `ability_priest_knockback_t3_desc` next heavy melee after wall stun with 5s BuffDuration. | missing scope, high |
| `venator_hex_lined_snap_trap` C vs R | T3 30% damage amp on enemy. | A `ability_priest_beartrap` ArmTime 0.5s, Lifetime 30s. D `hero_priest.3.Upgrades.2.IncomingDamagePercentFromCaster` and L T3 restrict the bonus to Venator vs revealed targets. R correct. | C misleading, high |
| `venator_ira_domini` R/F/C | C three stakes and T1 speed. F mentions T3 blessing without its effect. | A `ability_priest_weaponswap.ExecuteThreshold` 8% (L `ExecuteThreshold_postfix`). L `ability_priest_weaponswap_desc` final stake bonus pure damage and execute. L T3 every stake blessed. | missing, high |
| `mina_rake` C vs R | 25 HP heal without trigger, no kill threshold. | L `ability_vampirebat_steallife_desc` heal per kill, executes only nonheroes below 60 HP, aim to float. A MissingHealthDamagePercentage 6 before T3 +7. R has kill gate. | C misleading, high |
| `mina_sanguine_retreat` C/F | Brief recast and 0.65s untargetability. F lists T3 +1 recast without base. | A `ability_vampirebat_batblink` MaxRecasts 1 in RecastWindow 4s. D `hero_vampirebat.2.Upgrades.0` adds 8 bullets on cast in addition to fire rate. | missing, high |
| `mina_love_bites` R/F/C | F T3 −5 cooldown with no base, C drops both proc gates. | A `ability_vampirebat_lovebites.PerTargetCooldown` 10s independently per victim, L T1/T3 slow and rate only on proc. A also gives BuildUpPerShot, PerDagger and PerBat. | missing, high |
| `mina_nox_nostra` C vs R | “extra projectiles → self 2 bats” appears fixed. | A `ability_vampirebat_batswarm` BatCount 75, BatPerSecond 30, BonusBatsMax 50. L base + D `hero_vampirebat.4.Info1.Alt` permanent +2 per Love Bites hero proc. R links the abilities correctly but omits count and cap. | misleading, high |

### Team and scaling verification on the pinned commit

A final `git diff --name-only c713fabc7aabd8690be759f883e0fcce58396ae7 -- calc ontology/structured/query.py ontology/structured/entities.json ontology/structured/relations.json ontology/structured/rules.json ontology/mechanics/wiki_lookups.md ontology/mechanics/formulas.md` showed the four structured files had changed during review. Calculator and prose inputs still matched. Replayed the cards and scaling checks directly from Git in memory (~0.8 s), without checking anything out. All team, unit and tier findings above reproduced on the pinned files. The changes in progress were not evaluated.

```python
import json, pathlib, subprocess, types, unittest.mock
sha='c713fabc7aabd8690be759f883e0fcce58396ae7'
def show(f):return subprocess.check_output(['git','show',sha+':ontology/structured/'+f]).decode('utf8')
q=types.ModuleType('committed_query')
q.__file__='ontology/structured/query.py'
with unittest.mock.patch.object(pathlib.Path,'read_text',lambda path,**kw:show(path.name)):
    exec(compile(show('query.py'), q.__file__, 'exec'),vars(q))
print(q.team_cards('Abrams,Dynamo,Kelvin,Vindicta,Infernus,Pocket'))
print(q.hero_card('Drifter',compact=True))
for name in ('Frost Grenade','Concussive Combustion',"Baba's Brew",'Quantum Entanglement','Napalm','Rejuvenating Aurora','Assassinate','Arctic Beam','Crow Familiar','Barrage','Shoulder Charge'):
 print(name,[line for line in q.ability(name).splitlines() if 'upgrade:' in line or 'applies ' in line])
E=list(q.entities.values())
v=[(e['id'], c['scale']) for e in E if e['type']=='ability' for u in e.get('upgrades',[]) if u.get('text') for c in u['changes'] if c.get('scale',{}).get('coefficient')]
print(len(v),len(set(i[0] for i in v)))
for e in E:
 if e['id'] in ('ability:apollo_flawless_advance','ability:lash_ground_strike','ability:drifter_rend','ability:viscous_puddle_punch','ability:billy_bashdown','ability:baba_baba_s_brew'):
  print(e['id'],e['upgrades'][2])
print([r for r in q.relations if r['s'] in ('ability:vindicta_assassinate','ability:drifter_bloodscent') and r['o']=='effect:weapon_damage'])
```

### Grey Talon, Viscous, Paradox and Holliday

| ID and scope | What the model gives | What the game files establish | Verdict, confidence |
|---|---|---|---|
| `grey_talon_charged_shot` C vs R | “early detonation → self” drops its object. | L `ability_immobilize_trap_desc` shooting the trap detonates it early with increased radius. A `ability_immobilize_trap.ChargedShotHitRadiusScale` 30. F/R correctly link Spirit Snare. | C misleading, high |
| `grey_talon_rain_of_arrows` R/C | Base 3 damage, T1 slow, T3 two lifesteals and evasion. C loses the slow trigger and multishot count. | A `ability_power_jump.BulletSplitShot` 5, L `ability_power_jump_t1_desc` airborne weapon damage slows, T3 all three 30% bonuses only airborne. R correct. | C missing, high |
| `grey_talon_spirit_snare` C vs R/F | Curse, silence, disarm and interrupt listed, no explicit item lock in C, no arm time. | A `ability_immobilize_trap.ArmTime` 2s. GlitchModifier includes Muted. L base explicitly prevents item usage. R/F say so. Slow duration not separately clear. | C missing, high |
| `grey_talon_guided_owl` R/F/C | Impact stun 0.75s, F alone shows T3 execute after hit. | A `ability_guided_arrow` ExplosionRadius 12, BonusTechPowerPerKill 8. L base permanent SP per hero killed. L T3 below 22% **after** hit. | missing, high |
| `viscous_splatter` R/F | Puddle slow 28%, F has PuddleDuration 10 via scaling. | L `viscous_goo_grenade_bounce_desc` / `_puddle_desc` and A SecondHitDamagePercentage, ThirdHitDamagePercentage, FourthHitDamagePercentage, PuddleSlideBuff. Repeat hits at 50/38/26%, faster slide for self/allies. | missing, high |
| `viscous_the_cube` C vs R | Invulnerability and healing look cost-free. T1 speed without timing. | L `viscous_restorative_goo_desc` / `_buff_desc` no new actions until exit, can exit early. D `hero_viscous.2.Upgrades.0` post-exit +2.5 speed and stamina recovery 30 for 8s. F has tradeoff, R lacks stamina effect. | misleading, high |
| `viscous_puddle_punch` R/C | R 24% slow with no timer. C drops parry and T3 heavy melee. | D `hero_viscous.3.Info1.Alt` ImpactDuration explicitly **Slow Duration** 3s, available as scale only. L `viscous_telepunch_desc` enemies can parry, friendly air control improves (A PunchFriendlyAirControl 30). | missing, high |
| `viscous_puddle_punch` E/R | R Damage still has ×0.6 melee. E T3 gives Damage −40 and heavy-melee ×0.6, dropping the instruction to zero the normal scaling. | D `hero_viscous.3.Upgrades.2.Damage.Scale` Multiply true, Value 0, Type melee. DamageHeavyMelee and UseHeavyMelee replace it, also clear in L T3. | cannot express scale removal from retained numbers alone, high |
| `viscous_goo_ball` R/C | Correct enemy impact stun and two self resists. | A `viscous_goo_bowling_ball` 35/35 for 11s, StunDuration 0.5. Missing wall bounce, double jump from L and BallHitRadius 1.8 scaling. | core fine, mobility missing, high |
| `paradox_pulse_grenade` C vs R | “damage amp → enemy 4% 8s” implies team amp, once. | L `citadel_ability_chrono_pulse_grenade_desc` stacking per pulse for Paradox alone, A PulseInterval 0.8s and RadiusIncreasePerPulse 1m. R has beneficiary, no cadence or expansion. | misleading, high |
| `paradox_time_wall` R/F vs C | F has 64% slow on touch, T2 silence and ally bullet bonus. Missing enemy projectile stop and friendly bullet acceleration in R/F. T3 text +2 charges next to +3 delta. | L `citadel_ability_chrono_time_wall_desc`, A TimeScaleDuration 0.5, TimeWallTimeScaleFriendly 2. C has correct objects. D `hero_chrono.2.Upgrades.2.AbilityCharges` 3 vs L T3 +2, like Flying Slash. | missing interaction, misleading charge delta, high |
| `paradox_kinetic_carbine` C vs R | C fixed 0.4s time stop and speed without value. F has max qualifier and speed scaling but no minimum. | A `citadel_ability_chrono_kinetic_carbine` MinSlowDuration 0.25 vs MaxSlowDuration 0.4, SpeedChange 25 + 0.13 SP during charge. L base spirit hit with weapon scaling. | C misleading, high |
| `paradox_paradoxical_swap` R/C vs F | Appears single target even when upgraded, only T1 barrier linked. | L `citadel_ability_chrono_swap_t3_desc` all enemies within 7m of hit target and +10% max HP damage. F correctly states this, E has T1 barrier scaling. | C/R missing, high |
| `holliday_powder_keg` C vs R | Delayed explosion and burn. R says burn stacks. | L `ability_explosive_barrel_desc` gun, melee or another barrel can detonate early. Overlap stacks damage. | missing trigger, high |
| `holliday_bounce_pad` R/C | Launches anyone, speed ally/self, stun enemy. | L `ability_bounce_pad_desc` landing explosion limited to once per person per pad. R correctly distinguishes launch from landing upgrades. | missing limit, high |
| `holliday_crackshot` R/F/C | Off-cooldown headshot slow and T2 shred. F shows T3 refunds. | L `ability_crackshot_desc` ignores range falloff, excludes objectives, NPC cooldown reduced by 50% even before T3. | missing, high |
| `holliday_spirit_lasso` R/F | 2.25s pull and stun, +1.25s on pad, T2 +0.75s. | A `ability_gravity_lasso.AbilityDuration`, BouncePadExtendDuration and D `hero_astro.4.Upgrades.1`. C keeps interaction in words. | fine, high |

### Wraith, Apollo and Infernus

| ID and scope | What the model gives | What the game files establish | Verdict, confidence |
|---|---|---|---|
| `wraith_card_trick` E/R | Only 0.6s cooldown, no connection from cooldown to generating cards. | D `hero_wraith.1.Headers.AbilityCooldown.Scale` 0, but Other.CardResourceGenPctScale is **Card Summon Rate** 68 with cooldown coefficient −1. A `citadel_ability_card_toss` gives generation by hit, crit, melee and reduced non-player gains. | missing distinct scaling link, high |
| `wraith_card_trick` C vs R | Random suit summary lists all effects without mapping them. R correctly separates club, diamond and heart/joker on hero hit. | D `hero_wraith.1.Info2` and Info3, L `ability_header_card_toss_suits_desc` joker all suits. Missing spade bonus 60 (L SpadeDamageBonus_postfix %), A HeartHealNonHeroRatio 0.5 and duration scaling for club/diamond. | missing, high |
| `wraith_project_mind` R/F/C | C teleport and T2 barrier, E has spirit scaling. No cast time. | A `citadel_ability_projectmind.AbilityCastDelay` 1s. D `hero_wraith.2.Upgrades.1` confirms 300 + 1.7 SP for 5s. | missing delay, high |
| `wraith_full_auto` R/C | R only applies fire rate. F shows MagicDamagePerBullet scaling and T3 unlock. | A `citadel_ability_wraith_rapidfire.MagicDamagePerBullet` 2 + 0.045 SP while active, L T3 unlimited ammo and stronger scaling. C mentions bonus spirit but omits per-bullet amount and ammo. | missing, high |
| `wraith_telekinesis` C vs R | Lift, stun, silence, disarm, slow and locks together. F separates phases but leaves slam durations blank. | A `citadel_ability_psychic_lift.LiftModifier` Stunned and nested silence/disarm, L `citadel_ability_psychic_lift_slam_desc` movement items/abilities and stamina blocked on slam. AbilityDuration 2.25s, T3 calls +1.5s debuff duration. Nested masks alone do not prove simultaneous full lock through both phases. | C misleading, high on phases, medium on exact sub-timers |
| `apollo_disengaging_sigil` R/C | Slow and T1 fire rate alone. | D `hero_fencer.1.Upgrades` also +25% bullet speed 8s, T2 player hit restores 1 stamina and resets air limits, T3 recast within 4s. F preserves these. | R/C missing, high |
| `apollo_riposte` R/F/C | Blocks melee and spirit for 0.3s. Separate invulnerability after successful deflection with no timer. | D `hero_fencer.2.Info1.Main.Props` calls ParryWindow 0.3 **Invulnerability Duration**. A `ability_fencer_riposte.AbilityChannelTime` 0.8s. The 0.3s block window is unsupported. L base covers ability and melee damage. Spirit damage and ability damage are distinct categories, as Venator's weapon-damage Gutshot illustrates. | misleading, high on label, medium on actual timing |
| `apollo_riposte` C vs R | Invulnerability, slow and knockback appear automatic, 75% lifesteal general. F mentions reflection under a spirit block. | L `ability_fencer_riposte_desc` reflected bullets cannot trigger counter. A successful deflection enables a dash to that hero. Counter hit needed for enemy effects. L T3 lifesteal only against that target. R keeps hit and T3 gates, loses bullet exclusion. A also has DamageThreshold and AbilityLifestealPercentHero fields without clear triggers. | misleading, high |
| `apollo_flawless_advance` C vs R/F | T1 heal 35 with no trigger in C. | L `ability_fencer_lunge_t1_desc` perfect hero hit. A MaxStabs 3, PerfectHoldTimeStart 0.525 and PerfectWindowDuration 0.25. E T1 has heal coefficient 1.3 SP, F only 35. T2 resist during lunge, no unconditional buff. | C misleading, high |
| `apollo_flawless_advance` E | T3 three 1.15 SP coefficients with no operator. | D `hero_fencer.3.Upgrades.2` BaseDamage, MaxDamageBeforePerfect and PerfectDamage all set Scale.Multiply true. For PerfectDamage, multiplying 1.55 by 1.15 gives 1.7825. Adding gives 2.70. Only the former respects the flag. | cannot express multiplier vs increment, high |
| `apollo_itani_lo_sahn` E/F | T1 “+8s Time Window”. | D `hero_fencer.4.Headers.DashRange` 27, Type distance and Scale.Type range. Upgrades.0.DashRange 8 is extra reach. Misleading generic L DashRange_label and DashRange_postfix reproduce the same conflict as Shiv. | false unit, high |
| `apollo_itani_lo_sahn` R/F | No half-health gate. F T3 “IGNORED[]% Max Health Damage”. R correctly marks hero control uncleanseable and 70% less damage **on enemies**. | A `ability_fencer_ultimate` ImpactDamage 70 + 0.77 SP missing, DelayedDamage 200 + 2.6 SP present, LowHealthEnemyThresholdPct 50 and BonusDamagePercent 60, T3 adds 60 to that bonus. L base supports bonus vs half-health. L T3 placeholder cannot justify % max HP damage. | misleading, high |
| `infernus_napalm` C vs R | 16% damage amp on enemy and T2 20% lifesteal look universal. | A `ability_incendiary_projectile.IncomingDamagePercentFromCaster` and D `hero_inferno.1.Upgrades.1.LifestealPercentHero` restrict amp to Infernus and lifesteal to coated heroes. F correct. | C misleading, high |
| `infernus_flame_dash` R/F | 3s dash, 30 spirit DPS while in trail with no independent trail window, T2 +1s. | A `ability_flame_dash.GroundFlameDuration` 4s and AuraLingerDuration 1s. Neither is guaranteed exposure time. | missing, high |
| `infernus_afterburn` R/F | Correct 14 DPS/3s and outgoing spirit penalty. Omits buildup and extension amounts. | A `ability_afterburn` BuildUpBulletPercentPerHit 8.1, CritBuildup 15.4, RefillDuration 0.5 and RefillDurationCrit 1. L T3 adds 3s to **maximum** only, ability refresh stays at base. | missing, high |
| `infernus_concussive_combustion` C vs R | “blocks interrupt → self” and T2 lifesteal without bounds, delay unspecified. | L `ability_fire_bomb_desc` once cast, this ability cannot be interrupted. A ExplodeDelay 3.25s. L T2 lifesteal on explosion only. R correctly scopes both effects. | C misleading, high |

### Celeste and Ivy

| ID and scope | What the model gives | What the game files establish | Verdict, confidence |
|---|---|---|---|
| `celeste_light_eater` R/F | 15 damage per attack and 18% spirit lifesteal against blasted targets. | A `ability_unicorn_radiantblast` FlareDamage 40 separate from Damage 15. L base and F condition preserve follow-up by Celeste over the mark, both coefficients present. | fine, high |
| `celeste_dazzling_trick` R/F | Correct silence gate and link to Shining Wonder, C calls it “extra bounce → self”. No explosion numbers. | A `ability_unicorn_prismaticguard` BarrierDamagePercentage 50, ExplodeRadius 14. L T3 allows Shining Wonder bounce, does not quantify another bounce added to the cap. | missing, high |
| `celeste_radiant_daggers` C vs R/F | 6% ×6 and T3 9% rate for 30s, no hero gate or per-stack label on rate. | A `ability_unicorn_luminousstrike` PreExplosionDuration 1.4s and BuffMaxStacks 6. L base grants stacks on enemy hero hits, D `hero_unicorn.3.Upgrades.2` +5 amp and 9 rate per stack. R/F retain these conditions. | C misleading, high |
| `celeste_shining_wonder` R/F/C | Slow and dash penalty on impact, F T3 +6 bounces without base. | A `ability_unicorn_dazzlingorb` MaxBounces 8, BounceRadius 15m, BounceGrace 3.25s. L base lingers and prioritizes heroes. | missing, high |
| `ivy_entangling_thorns` C vs R | T3 root 1.6s beside slow and DPS. | L `citadel_ability_tengu_urn_t3_desc` 2s in the thorns required, A AbilityDuration 4s. R correctly separates exposure from root time. | C misleading, high |
| `ivy_kudzu_connection` R/F/C | Full linked bonuses for 12s. C loses line of sight. F T3 always active beside AbilityDuration −13. | L `citadel_ability_tangotether_desc` 50% bonuses when unconnected, connection needs sight, healing replicated. A TotalTetherTargets 1. L T3 overrides timers, so 12 − 13 is no usable duration. | missing solo state, high |
| `ivy_stone_form` C vs R | 6% self heal and stun, no denominator or landing timing in effect lines. | A `citadel_ability_tengu_stone_form.MaxHealthRegen` and L base confirm max HP, nearby stun on slam. R distinguishes both. DragModifier alone does not settle a separate player effect. | C missing, R fine, high |
| `ivy_air_drop` C vs R | “damage reduction → ally 20%” reads as protection. Damage bonus and barrier appear simultaneous. | A `citadel_ability_tengu_airlift.AllyOutgoingDamagePercent` −20. L base ally cannot attack while carried. Both gain +20% outgoing for 8s **after** flight, T2 barrier on ending. R keeps these phases, E effect:damage_reduction is damage_dealt. | C misleading, high |
| `ivy_air_drop` R/F/C | 100s cooldown, no recent-damage restriction or cast-dependent cooldown. | L `citadel_ability_tengu_airlift_desc` taking damage briefly disables use, ally cast reduces cooldown by 30%. A InterruptCooldown 3.5, CooldownReductionPctOnOthers 30, FlyingModifier also disables shooting/melee. | missing, high |

The most useful controls were cases where the long card retained the trigger and the short one lost it. The simplest check is to read the same effect in both modes, then ask which actor benefits and what must happen first. The source file remains necessary for upgrade operations, alternative modes, thresholds and windows absent from both.

### Hero verification against committed files

At 20:10 the working tree had acquired changes to query.py and generated JSON from concurrent work. Re-ran both card modes and the numeric loop above against the pinned files in memory, substituting the following setup for the import. Under 1s. Same differences and 282 retained scaling rows, no retained tuple disagreed. Apollo still reads +8s Time Window, Riposte still assigns 0.3s to blocks, Puddle Punch still has a blank slow duration. Verified every sampled ability ID appears in the appendix and every comparison row has four columns.

```python
import types, subprocess
from unittest.mock import patch
commit = 'c713fabc7aabd8690be759f883e0fcce58396ae7'
def pinned(filename):
    return subprocess.check_output(['git', 'show', commit+':ontology/structured/'+filename]).decode('utf8')
q = types.ModuleType('query')
q.__file__ = 'ontology/structured/query.py'
with patch.object(Path, 'read_text', lambda path, **kw: pinned(path.name)):
    exec(compile(pinned('query.py'), q.__file__, 'exec'), q.__dict__)
for h in sample:
    for compact in (True, False):
        print(q.hero_card(ac[h]['Name'], compact=compact))
```

## Regression tests and public interface review

The owner asked for tests and implementation review during the read-only audit. Kept production files untouched. Added only eval/test_gameplay_regressions.py beyond the two reports. Initial test file and working notes survived a PC restart. Reran git status --short, git log, git ls-remote origin refs/heads/main, gh issue view 2 --repo sorenpaetau/deadlock-coach --json title,body,state,url. The timer update landed at f050058, present in c601ec02f350736534606559174f89bbc4ee635f on remote main. No calculator commit between the initial sample and this check. Read the AGENTS updates on objective evidence and leaving judgment to the model.

Ran python -B -X utf8 -m unittest -v eval.test_gameplay_regressions and python -B -X utf8 -m unittest ontology.structured.test_interactions. In-memory pinned run used the harness above with rev set to the commit under test, then the following snippet. For the original revision the first 16 test methods ran before adding AbilityNumbersTests, which targets the new API. To repeat on that revision now, omit AbilityNumbersTests from the suite.

```python
import unittest,io
from eval import test_gameplay_regressions as cases
c=types.ModuleType("deadlock_calc")
c.__file__=str(Path('calc/deadlock_calc.py').absolute())
exec(compile(subprocess.check_output(["git","show",rev+":calc/deadlock_calc.py"]),c.__file__,'exec'),c.__dict__)
cases.query, cases.calc=q,c
suite=unittest.defaultTestLoader.loadTestsFromModule(cases)
stream=io.StringIO()
res=unittest.TextTestRunner(stream=stream).run(suite)
def group(x):return getattr(x,"test_case",x).id().split('.')[-1]
print(rev,"methods",res.testsRun,"failed subcases",len(res.failures),"errors",len(res.errors),"skipped",len(res.skipped))
print(collections.Counter(group(t) for t,e in res.errors+res.failures))
for t,e in res.errors:print(e[-250:])
for t,e in res.failures:
 if "operators" in str(t):print(t,e.splitlines()[-1])
```

The original 16 methods gave 26 assertion failures including subtests, no import or runtime errors. f050058 reproduced all of them and eight more failures across four methods on the new ability_numbers API. Existing 23 interaction tests passed on c601ec0, about 1.4 s. New tests took ~0.1 s plus imports. The two selfcheck corruption tests modify only the loaded dictionary under unittest.mock.patch.dict. No game file ever changes. To reproduce the Windows CLI issue use a cp1252 stdout pipe for python -B ontology/structured/query.py hero_card Haze --compact and repeat with -X utf8. Compared documented answer predicates with collections.Counter(r['predicate'] for r in q.answers_for_effect_rows('healing')). Checked q.graph_for('hero','Seven')['edges'] for Power Surge. A public-interface reader also reproduced the JSON build in memory on 6848dbb, compared with tracked data and ran the README examples. The calculator reviewer tried negative and out-of-range arguments and checked missing card handling.

## Retest on the timer update

Repeated the row resolver and the Dispel confirmation join with rev = "f050058". All the cited source paths still resolved and the same 12 positives were unreachable in the pair answer. Rendered the 60 abilities, both versions of the 40 item cards and the original six-hero team. Compared added rows and changed values to c713fab by subject, predicate, object, target, tier and part. This join is only for finding candidates because multiple stages of a spell can share that key. Checked T2 and T3 Stalker's Mark and Willpower against ability-cards. Reviewed durations in q.applications with no duration_s, grouped by duration_note, then printed candidate timers from the underlying item/ability-data keys. Used the entity src for Mystic Reverb after a localization stem (upgrade_tech_bleed) failed as an internal item key. Control hits and changes since the blind read are summarized in the report.

```python
for k in q.slots:
    out = q.ability_numbers(k, tier=3, spirit=22, cdr_pct=20, range_pct=20, duration_pct=20)
    for p in out['properties']:
        if p['value'] < 0 or p['unit'] == 's' and not re.search('Time|Duration|Interval|Delay|Cooldown', p['field']):
            print(k,p['field'],p['value'],p['unit'])
    hkey, slot = E[k]['src'].split('#')[1].split('.')
    for field, header in AC[hkey][slot].get('Headers',{}).items():
        if not isinstance(header,dict): continue
        sc = header.get('Scale') or []
        for scale in sc if isinstance(sc,list) else [sc]:
            if scale.get('Value') == 0: print(k,field,header)
for a,b in [('Superior Cooldown','Card Trick'), ('Greater Expansion','Static Charge'),
            ('Superior Duration','Naptime'), ('Extra Charge','Assassinate')]:
    print(q.interaction(a,b))
```

Confirmed the negative timer on Ivy T3, seconds for 29 charge fields and wrong scaling on explicit zero coefficients. Checked revised query.py ability_numbers and _modifiers, then inspected ability-cards.json headers on each candidate and reviewed the T3 text. For Baba, verified negative base shred −15 from hero_baba.3.Info4. T3 should increase its magnitude to ~20, yet ability_numbers yields 13.667. The normal starting coefficients and the presence of a modifier category are separate facts.

## Final review cases

Some Headers.Scale entries are lists. A first simplified header loop failed on list.get, so I repeated it with both forms handled, as shown above. All 16 tier-qualified confirmations lose at_tier when joining the source to graph_for('hero', q.slots[source]['s']) and selecting edges where s is the rule id, p is confirmed_on, o is source. The two additional interaction tests for Greater Expansion and Extra Charge bring the final run on c601ec0 to 22 methods. 18 have at least one red assertion, 4 pass, 36 failing assertions counting individual subtests, zero exceptions or skips. This is an adversarial selection, not a game-wide error rate. The initial 16-method run excludes these last two cases and the four timer API cases.

## Wiki supplement on main, 92cbb8ad

git diff c601ec0 HEAD -- ontology/mechanics/wiki_lookups.md and Get-Content -Encoding utf8 ontology/mechanics/wiki_lookups.md | Select-Object -Skip 425 -First 73 revealed new named exceptions in §§13.1–13.3. This was a docs-only change. Used the same harness with rev = '92cbb8a'.

```python
for n in ('Static Charge','Binding Word','Shoulder Charge'):
    print(q.ability_numbers(n, target_resist_pct=25))
for src,effect in [('Knockdown','stun'),('Static Charge','static charge'),('Static Charge','stun')]:
    print([r['how'] for r in q.answers_for_effect_rows(effect,src) if r['answer']=='Debuff Reducer'])
print(q.interaction('Superior Duration','Knockdown'))
print([r for r in W if r.get('s')=='item:debuff_reducer'])
```

Both exclusions returned by rule. The 3.5s delay and 2.625s countdown disagree on the same call. Warden's escape time stayed 2.8s and only the root shortened. Added tests for the wiki exceptions and the consistency of the two timing views. Final regression run on this revision has 24 methods, 20 with failures, 4 passing controls, 39 failures with subtests, no errors or skips. The test suite targets known defects. The wiki exceptions were not measured in game.

## Isolation check and first green results

A live run caught another agent updating wiki_facts.json ahead of generated relations, making test_build_out_is_deterministic temporarily red. To prevent edits mid-run from affecting the published result I ran both suites against a temporary export of the committed revision. No checkout change, no rebuild in the shared repository. The 23 original tests passed, the 24 adversarial methods gave the failures above, about 2.6 s total.

```python
from pathlib import Path
import tempfile,shutil,subprocess,sys,io,zipfile
rev='92cbb8ad'
with tempfile.TemporaryDirectory() as folder:
    root=Path(folder)
    z=subprocess.check_output(['git','archive','--format=zip',rev,'calc','ontology/structured','ontology/QUESTIONS.md','ontology/mechanics/effects.md'])
    with zipfile.ZipFile(io.BytesIO(z)) as a: a.extractall(root)
    test=Path('eval/test_gameplay_regressions.py')
    (root/test.parent).mkdir()
    shutil.copyfile(test, root/test)
    for entry in ['version.txt','localizations/english.json']+['json/'+file+'.json' for file in ['hero-data','ability-data','ability-cards','item-data','item-cards','item-investment-data','soul-unlock-data']]:
        path=Path("data/deadlock-data/data")/entry
        (root/path.parent).mkdir(parents=True,exist_ok=True)
        shutil.copyfile(path,root/path)
    for mod in ['ontology.structured.test_interactions','eval.test_gameplay_regressions']:
        p=subprocess.run([sys.executable,'-B','-X','utf8','-m','unittest','-v',mod],cwd=root,text=True,encoding='utf8',capture_output=True)
        print(rev,mod,p.returncode,p.stderr.splitlines()[-3:],sum(line.endswith('... ok') for line in p.stderr.splitlines()))
        if "ERROR:" in p.stderr or (p.returncode and mod.startswith("ontology.")):print(p.stderr[-1200:])

```

Then ran both new test classes and the calculator cases against the working files with python -B -X utf8 -m unittest -v eval.test_gameplay_regressions while the parallel changes were still uncommitted. The Static Charge timing and rule exception methods went green. Assassinate's charge count unit was fixed, Afterburn still showed seconds. This left 18 red methods, 6 green and 35 failing assertions. Retested the pair output and ability_numbers directly to check the reason for the changed results. git ls-remote origin refs/heads/main still returned 92cbb8ad2b5ea1f6e9159a5f4f2eb1b9b6c90abc. Use that commit for the stable baseline and rerun against any newer fixes.
