# Theorycraft log: Rem and Celeste builds from first principles (2026-12-12)

Task: design builds for Rem and Celeste from rules + numbers only (step 1, closed book), then compare with
`stats/heroes/*.md` (step 2). Python: `C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe` ($py).

## Step 1 (closed book)

### Files opened
- calc/README.md
- ontology/heroes/rem.md
- ontology/heroes/celeste.md
- ontology/mechanics/economy_and_slots.md
- ontology/mechanics/formulas.md, effects.md, removal_and_immunity.md, healing_and_antiheal.md,
  damage_and_stacking.md, channels_and_interrupts.md, macro.md (all read in full)
- out/items.md (read in full, two pages: lines 1-638, 639-945)
- Not opened in step 1: playbook/, stats/, sources/, data/sources/, eval/ (other than writing eval/theorycraft/), AGENTS.md
  (AGENTS.md is auto-injected as CLAUDE.md context by the harness; I did not use it for builds).

### Calculator runs (step 1)
Helper: scratchpad `f.py` runs `calc/deadlock_calc.py` with the given args and keeps only the stat lines.
`$py calc\deadlock_calc.py <hero> --souls N --tiers a,b,c,d --items ... [--compare ...]`

Rem
- `Rem --souls 0`: bullet 16.64, burst 64.0, sustained 40.2, HP 650.
- `Rem --souls 3200 --tiers 1,1,1,1 --compare` 14 T1 items: per 1k souls, Extended Magazine sustained +16.3
  (+28.2%, clip 13->17), Rapid Rounds +8.7 sustained / +17.3 burst, HVR +9.8, Extra Health +359 HP/1k,
  Extra Spirit +34 Pillow dmg/1k.
- `Rem --souls 4600 --items "Extended Magazine" "Extra Health" --compare ...`: Titanic Magazine (+800) +20.7%
  sustained (15.9/1k), Swift Striker +18.8%, Battle Vest +27.5% bullet EHP.
- `Rem --souls 7000 --items Titanic, Extra Health, Swift Striker --compare ...`: Opening Rounds +27.3% (16.0/1k,
  crosses Weapon 4,800), Escalating Resilience +47.1% (13.9/1k), Burst Fire +34.9%, Toxic Bullets +27.3%.
- `Rem --souls 15000 --items EscRes, Fortitude, Opening, Swift, Battle Vest --compare` T4s: Glass Cannon +58.3%
  DPS / -13% HP, Ricochet +21.6%, Frenzy +19.9%, Lucky Shot +16.8%, Bullet Resilience +61% bullet EHP,
  Spirit Resilience +49.5% spirit EHP.
- Build A checkpoints: 4,800 -> sustained 79.6, HP 1,213; 14,400 -> 130.6, HP 2,275, EHP 4,268/2,275;
  28,800 -> 195.8, HP 2,865, EHP 5,375/2,865 (hybrid with Spirit Resilience instead of Intensifying Mag:
  188.5, EHP 5,487/4,178).
- Build B (tank) checkpoints: 5,600 -> sustained 62.6, HP 1,521, EHP 1,855/1,521; 14,400 -> 73.7, HP 2,250,
  EHP 4,221/3,214; 28,800 (Extra Regen sold) -> 93.1, HP 3,256, EHP 6,110/4,652.
- Abrams with Rem's tank items at 28,800: HP 4,548, EHP 8,532/6,497.
- Pillow battery test `Rem --souls 16000 --tiers 3,1,1,2 --items "Rapid Recharge" "Improved Spirit" ...`:
  SP 86, Pillow 312.8 (358 vs target with Mystic Vulnerability); Boundless +68.5 Pillow.

Celeste
- `Celeste --souls 3200 --tiers 1,1,1,1 --compare` T1s: Extended Magazine sustained +24.5% (9.1/1k), Extra Spirit
  +17 SP (Light Eater on-hit 17.6 -> 23.4, +32.8%).
- Build A checkpoints (`--target-spirit-resist 0`): 4,800 -> sustained 45.6, SP 26.6, on-hit 24.1, HP 1,267;
  14,400 -> 89.4, SP 67, on-hit 37.8, HP 1,777; 28,800 (tiers 3,2,3,2) -> 132.4, SP 147, on-hit 116.4,
  HP 2,577, spirit resist 17%.
- Build B checkpoints: 4,800 -> sustained 31.9, SP 36.5, HP 1,267; 13,600 -> 42.3, SP 98, Daggers 186.7,
  ult 317.8; 29,600 -> 52.6, SP 186, Daggers 242.3, ult 410.5, HP 2,205.
- Scratchpad `celeste_fight.py` (hand model: gun sustained x T + Light Eater on-hit x sustained shots x
  uptime + flare + Daggers casts + 1 ult hit). 10 s single target: A 1,018 / 2,377 / 4,477;
  B 1,015 / 2,895 / 4,796. 20 s: A 1,680 / 4,062 / 8,041; B 1,553 / 4,181 / 7,356.
  At A CP3 the gun+on-hit is 72-81% of the damage, and two thirds of A's damage is spirit.

### Step 1 outputs written
- eval/theorycraft/rem.md, eval/theorycraft/celeste.md, eval/theorycraft/notes.md (step 1 complete before
  any stats/ file was opened).

## Step 2 (behaviour layer)
- Opened stats/heroes/rem.md and stats/heroes/celeste.md (only these two files from stats/).
- Rem: Eternus players buy a support kit (Guardian Ward 93%, Healing Booster 80%, Divine Barrier 63%, Extra
  Charge 88%, Echo Shard 28%); overlap with my Build A is only High-Velocity Rounds and Opening Rounds.
- Celeste: Extra Regen 94%, Greater Expansion 91%, Torment Pulse 85%, Spirit Shielding 81%, Opening Rounds 75%,
  Spellslinger 30%; Light Eater maxed first by 67% (agrees with my core reasoning).
- Appended "Compared with what top players buy" to eval/theorycraft/rem.md and celeste.md; sections 1-6 left
  unchanged. No calculator runs in step 2.
