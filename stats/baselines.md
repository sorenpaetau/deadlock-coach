Behaviour, not instruction: what players in Eternus-level lobbies did. Game build 6913 / 2026-12-01 to 2026-12-11 (UTC, start of match), i.e. since the 2026-11-30 patch / sample: 2,030 Eternus matches (24,360 player-matches).


# Baselines

Rank filter: ranked normal-mode matches whose average badge (both teams) is >= 111 (Eternus), unless a line says >= 101 (Ascendant and above), which is used where the Eternus sample is too small.
Numbers from the SQL endpoint (/v1/sql, DuckDB over the match_player table) unless a section says otherwise.

## Net worth by game time (souls)
The game records stats every 3 min to 15:00, then every 5 min; these are those sample points. Players are counted at a time only if the match lasted that long, so late points lean to long games.

| time | p25 | median | p75 | players |
|---|---|---|---|---|
| 3:00 | 1,703 | 1,812 | 1,991 | n=24,517 |
| 6:00 | 3,579 | 3,939 | 4,375 | n=24,517 |
| 9:00 | 6,278 | 6,884 | 7,643 | n=24,493 |
| 12:00 | 9,247 | 10,120 | 11,243 | n=24,433 |
| 15:00 | 12,482 | 13,640 | 15,165 | n=24,325 |
| 20:00 | 17,872 | 19,606 | 21,840 | n=23,701 |
| 25:00 | 23,976 | 26,150 | 28,955 | n=21,122 |
| 30:00 | 30,127 | 32,752 | 35,982 | n=13,702 |
| 35:00 | 36,493 | 39,451 | 43,030 | n=5,203 |
| 40:00 | 42,845 | 46,313 | 50,644 | n=1,424 |
| 45:00 | 49,062 | 53,687 | 58,317 | n=299 |
| 50:00 | 57,052 | 59,590 | 66,489 | n=48, thin |
| 55:00 | 60,663 | 67,730 | 75,082 | n=12, thin |

Per hero, median net worth (players at that time in brackets):

| hero | 9:00 | 15:00 | 20:00 | 30:00 |
|---|---|---|---|---|
| Abrams | 6,688 (919) | 13,029 (911) | 18,678 (892) | 31,690 (516) |
| Apollo | 6,890 (566) | 13,501 (559) | 19,205 (542) | 31,843 (321) |
| Baba | 6,766 (222) | 13,270 (222) | 18,788 (216) | 31,082 (132) |
| Bebop | 6,728 (1114) | 12,832 (1105) | 18,215 (1081) | 30,295 (603) |
| Billy | 6,945 (453) | 13,675 (449) | 19,768 (443) | 32,986 (263) |
| Calico | 6,927 (614) | 13,685 (609) | 19,804 (598) | 33,285 (349) |
| Celeste | 6,955 (479) | 14,318 (472) | 20,630 (463) | 33,885 (268) |
| Deadman Danny | 6,777 (123) | 12,948 (122) | 18,340 (121) | 31,335 (66*) |
| Drifter | 6,669 (942) | 12,896 (937) | 18,652 (909) | 31,351 (507) |
| Dynamo | 6,544 (539) | 13,200 (532) | 18,923 (520) | 32,211 (300) |
| Graves | 6,892 (293) | 14,002 (292) | 20,525 (281) | 33,548 (162) |
| Grey Talon | 6,742 (568) | 12,984 (562) | 18,525 (549) | 31,950 (306) |
| Haze | 7,073 (1154) | 14,520 (1144) | 20,898 (1118) | 35,149 (654) |
| Holliday | 6,644 (633) | 13,208 (628) | 19,103 (608) | 32,077 (359) |
| Infernus | 7,101 (589) | 14,006 (587) | 20,122 (571) | 32,965 (343) |
| Ivy | 6,836 (397) | 13,689 (395) | 19,630 (385) | 33,430 (212) |
| Kelvin | 6,374 (180) | 12,641 (178) | 18,330 (171) | 31,582 (94*) |
| Lady Geist | 7,014 (453) | 15,011 (449) | 22,024 (441) | 35,437 (264) |
| Lash | 6,753 (1235) | 13,282 (1227) | 19,406 (1196) | 32,466 (703) |
| McGinnis | 6,998 (380) | 13,631 (379) | 19,679 (368) | 32,534 (201) |
| Mina | 7,224 (750) | 14,652 (745) | 20,916 (724) | 34,724 (445) |
| Mirage | 6,816 (243) | 13,642 (242) | 20,102 (238) | 33,765 (152) |
| Mo & Krill | 6,668 (371) | 12,971 (370) | 18,685 (359) | 31,710 (212) |
| Nurse Harrow | 6,035 (368) | 11,706 (363) | 16,712 (347) | 27,805 (190) |
| Paige | 6,548 (596) | 12,500 (591) | 18,022 (578) | 30,893 (335) |
| Paradox | 6,849 (892) | 13,229 (886) | 19,086 (861) | 31,555 (471) |
| Pocket | 7,800 (493) | 15,839 (491) | 22,116 (484) | 36,548 (307) |
| Rat King | 6,872 (176) | 13,735 (175) | 20,142 (169) | 32,948 (107) |
| Rem | 6,694 (368) | 13,170 (366) | 19,124 (356) | 32,242 (196) |
| Seven | 7,510 (738) | 15,938 (734) | 23,041 (715) | 37,782 (404) |
| Shiv | 6,937 (1031) | 13,351 (1023) | 19,280 (998) | 32,037 (577) |
| Silver | 7,038 (652) | 13,584 (648) | 19,051 (632) | 32,140 (362) |
| Sinclair | 6,764 (264) | 13,246 (263) | 18,906 (255) | 31,776 (160) |
| Solomon | 6,912 (317) | 13,680 (316) | 19,318 (305) | 31,631 (180) |
| The Doorman | 6,705 (339) | 13,405 (339) | 19,303 (330) | 32,099 (208) |
| Venator | 7,665 (823) | 15,886 (818) | 22,501 (791) | 36,176 (465) |
| Victor | 7,260 (262) | 14,662 (261) | 21,064 (254) | 34,768 (136) |
| Vindicta | 6,622 (787) | 12,833 (781) | 18,247 (759) | 31,346 (426) |
| Violet | 6,794 (547) | 13,199 (545) | 18,778 (530) | 31,772 (300) |
| Viscous | 6,646 (302) | 12,888 (302) | 18,514 (295) | 31,541 (174) |
| Vyper | 7,391 (483) | 15,456 (481) | 22,608 (471) | 37,863 (265) |
| Warden | 7,210 (867) | 14,984 (864) | 21,550 (846) | 35,067 (478) |
| Wraith | 7,310 (308) | 15,405 (305) | 22,716 (294) | 37,038 (168) |
| Yamato | 6,862 (663) | 13,450 (657) | 19,199 (637) | 31,472 (361) |

`*` = thin (under 100 players).

## Share of souls by source over time
From /v1/analytics/player-performance-curve (resolution=0 = absolute game time, badge >= 111). The curve gives the average cumulative souls from each source per player at each sample time; share = that source / sum of all listed sources. Kills/assists = hero kills, their soul orbs and assist souls. Objectives = guardians, walkers, base and mid-boss (the API's `gold_boss`). Other = crates/breakables, team bonus (comeback / objective share), Assassinate-type ability souls, item souls (Trophy Collector, Cultist, Goose Egg).

| time | lane creeps | neutral camps | kills/assists | objectives (boss) | other | sources sum (avg) | net worth (avg) | samples |
|---|---|---|---|---|---|---|---|---|
| 3:00 | 81% | 3% | 15% | 0% | 1% | 1,272 | 1,864 | n=24,372 |
| 6:00 | 66% | 5% | 17% | 2% | 9% | 3,506 | 4,015 | n=24,372 |
| 9:00 | 53% | 10% | 20% | 6% | 11% | 6,739 | 7,038 | n=24,348 |
| 12:00 | 47% | 13% | 20% | 6% | 14% | 10,357 | 10,365 | n=24,288 |
| 15:00 | 43% | 14% | 20% | 7% | 15% | 14,335 | 14,003 | n=24,180 |
| 20:00 | 39% | 16% | 21% | 8% | 16% | 21,113 | 20,131 | n=23,556 |
| 25:00 | 38% | 16% | 21% | 8% | 17% | 28,435 | 26,787 | n=20,988 |
| 30:00 | 36% | 16% | 22% | 8% | 18% | 35,802 | 33,449 | n=13,608 |
| 35:00 | 35% | 16% | 22% | 8% | 18% | 43,225 | 40,132 | n=5,148 |
| 40:00 | 36% | 16% | 23% | 7% | 18% | 50,879 | 47,124 | n=1,404 |
| 45:00 | 36% | 15% | 22% | 7% | 19% | 58,746 | 54,387 | n=288 |
| 50:00 | 38% | 15% | 20% | 6% | 21% | 65,408 | 61,303 | n=48, thin |
| 55:00 | 41% | 13% | 20% | 5% | 22% | 72,525 | 68,466 | n=12, thin |

## Match length and objective timing
Matches: n=2,030.

- Match length: p10 24:03, p25 27:22, median 30:44, p75 34:24, p90 38:04.
- Length histogram (5-min bins, matches): 5-10m: 2, 10-15m: 14, 15-20m: 52, 20-25m: 214, 25-30m: 614, 30-35m: 705, 35-40m: 312, 40-45m: 93, 45-50m: 20, 50-55m: 3, 55-60m: 1
- First Walker kill in the match (either team; objective `Tier2Lane*`): p10 11:32, p25 12:27, median 13:32, p75 15:25, p90 17:02 (n=2,024 matches with one).
- First Guardian kill (`Tier1Lane*`): p25 5:18, median 5:57, p75 6:44 (n=2,030).
- First Mid-Boss kill: p25 17:00, median 18:30, p75 20:21 (n=1,992 matches of 2,030 had one).

## Kills and deaths per 10 minutes (per player)
Per player-match, kills (or deaths) x 600 / match length in seconds; matches of 10+ min. n=24,493 player-matches.

- Kills per 10 min: p25 1.15, median 1.89, p75 2.79, mean 2.08
- Deaths per 10 min: p25 1.35, median 2.01, p75 2.72, mean 2.09
- Whole match (12 players): about 24.8 kills per 10 min.

## Shop items bought by game time (per player)
Cumulative count of normal-mode shop items bought up to that minute (156-item set; ability unlocks excluded). Counts purchases, so components later consumed by an upgrade and items later sold still count. Only players whose match lasted at least that long.

| time | p25 | median | p75 | mean | players |
|---|---|---|---|---|---|
| 5:00 | 2 | 2 | 3 | 2.5 | n=24,335 |
| 10:00 | 5 | 6 | 7 | 5.8 | n=24,313 |
| 15:00 | 8 | 9 | 10 | 9.0 | n=24,145 |
| 20:00 | 10 | 11 | 13 | 11.5 | n=23,521 |
| 25:00 | 12 | 14 | 15 | 13.8 | n=20,954 |
| 30:00 | 14 | 16 | 17 | 15.7 | n=13,594 |
| 35:00 | 16 | 17 | 19 | 17.5 | n=5,143 |
| 40:00 | 18 | 19 | 21 | 19.4 | n=1,400 |

Built by data_tools/build_stats.py from api.deadlock-api.com.
