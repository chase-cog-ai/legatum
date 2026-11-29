# Scout sentry duty: what Hard's Scouts do with it on and off (rules 69)

Follow-up to #524. Measurement only: no default, rule or pin changes. The `sentry` gene
stays 1.

## What was measured

600 six-seat scripted Hard games per arm on rules version 69, in two blocks of 300 seeds run
once each: primary (52401 to 52700) and held-out (152401 to 152700). Each seed was played
twice with the same map and factions: once with every seat on the built-in genes (`on`,
`sentry=1`) and once with one measured seat on `sentry=0` (`off`) and the other five
unchanged. The measured seat is `seed mod 6`. Nothing else differs inside a pair.

`sentry=0` turns off only `civilians.rs::post_sentry`, the post next to a suspected rusher.
`watch_approaches` (gene `sentry_posts`) and `sentry_needs_sites` are untouched.

The runner (`crates/sim/examples/scout_sentry.rs`) only observes. Each turn it reads the
measured seat's own orders and its own `player_view`: Scouts alive, Scouts given `SkipUnit`,
and at turns 40, 80, 120, 160 and 200 the share of tiles explored and the rival cities in
that view beside the true count. A Scout is "parked" while it is in a run of 10 or more
consecutive skip orders; the whole run counts.

## The seed that crashed

Primary seed 52561 has no `off` game. On master `956777cd` its turn resolution panics on
turn 132 (`movement.rs`, `no entry found for key`); the cause and fix are in #534. The
runner catches the panic and writes `{"arm":"off","seed":52561,"panicked":true}`.
`analyze.py` lists the seed and drops both of its games, so the primary block is 299 pairs
and every figure below is over complete pairs only. The `on` game of that seed finished
normally and is in the data file but in no figure. No held-out game panicked (300 pairs).

## Summary

Observed, measured seat only, `off` minus `on` (95% seed-bootstrap interval):

- Scout-turns that ended in a skip order fell from 19.43% to 11.91% in the primary block
  (-7.52, -9.60 to -5.41) and from 18.25% to 10.50% held out (-7.75, -9.78 to -5.76). About
  11% of Scout-turns are skips that sentry duty does not explain.
- Scout-turns spent parked fell from 9.64% to 6.22% (-3.42, -5.21 to -1.62) and from 8.28%
  to 6.10% (-2.18, -3.86 to -0.44).
- The seat's own view held more of the map at every checkpoint in both blocks. At turn 120:
  25.40% against 31.02% explored (+5.62, +4.52 to +6.73) and 24.77% against 30.13% held out
  (+5.36, +4.21 to +6.55).
- It also held more of the rivals' cities at every checkpoint in both blocks. At turn 120:
  39.86% against 49.13% of rival cities known (+9.27, +6.69 to +11.86) and 41.29% against
  50.42% held out (+9.13, +6.37 to +11.84).
- No game-result measure moved outside its interval in either block. Wins: 54 against 60 of
  299 (+2.01 points, -2.34 to +6.69) and 36 against 35 of 300 (-0.33, -4.00 to +3.33).
  Eliminations: +3.68 points (-1.67 to +9.36) and +1.00 (-4.67 to +6.67). Cities lost:
  -0.06 (-0.45 to +0.33) and +0.15 (-0.21 to +0.51). Final VP share: -0.56 points (-2.26 to
  +1.12) and -0.47 (-2.07 to +1.12). Every one of these intervals includes 0.
- Scouts lost: -0.10 (-0.26 to +0.06) and -0.13 (-0.31 to +0.05); both include 0.

## What this does and does not show

- Within a pair the gene on one seat is the only difference, so the differences in skip
  orders and in what the seat's view holds are caused by sentry duty. This matches the
  mechanism in the #524 diagnosis: a posted Scout is marked acted before frontier selection.
- It does not show that turning sentry off is better or worse. The duty exists to see an
  attack coming, and the results that would show its value (cities lost, eliminations, wins)
  have intervals that include 0 in both directions. A 300-pair block cannot exclude a win-rate
  change of about 4 to 7 points either way.
- More cities in view did not come with more cities taken (-0.20, -0.72 to +0.32 and -0.16,
  -0.56 to +0.23). Nothing here says the extra knowledge was used.
- All six seats are scripted Hard. The post exists to see an approaching army early
  (`intel_tests.rs::sentry_sees_four_turn_approach_and_triggers_early_defense`); this run
  has no human seat and is not the designer-seat hill-climb gate
  (`tools/hill-climb/README.md`).
- It is not the branch trace #524 asks for. It does not reconstruct the private recording,
  and it does not say which branch issued the remaining skips.
- Rules version 69 and scripted Hard AI only. It does not validate any later rules version,
  human play or other player counts.
- The per-faction rows are 17 to 51 pairs each and are descriptive only.

## Reproduce

Built from master `956777cd932811a2b824d2b7820b4b76729fa4e7` plus the runner in this
directory's PR.

```sh
cargo build --release -p legatum-sim --example scout_sentry
for block in "primary 52401" "heldout 152401"; do
  set -- $block
  ./target/release/examples/scout_sentry \
    --arm on --arm off:sentry=0 --games 300 --seed "$2" --out "$1.jsonl"
  gzip -n -9 "$1.jsonl"
done
D=docs/sim-results/ai-quality/scout-sentry
python3 $D/analyze.py primary.jsonl.gz heldout.jsonl.gz > summary.json
python3 $D/analyze.py primary.jsonl.gz heldout.jsonl.gz --md
```

The single crashed game: `scout_sentry --arm off:sentry=0 --games 1 --seed 52561`.

| File | SHA-256 |
| --- | --- |
| `primary.jsonl.gz` (committed: 600 rows, one per game, the runner's whole output) | `576d16270be096066e3fa6b24a026d3facb693df25cc502bd404b48bc885ef5a` |
| `heldout.jsonl.gz` (committed: 600 rows) | `531a0466c12c71ecf3ad635f4af6d7f8c3b9b671b461b6ff60cc326a7f925941` |
| `primary.jsonl` (uncompressed) | `b582217e9c85edd20475d97d99cdaa63d91f4b9dab48670c36d8c722d242381a` |
| `heldout.jsonl` (uncompressed) | `879213e4f4428442f67b709b60b616a90387c63648c4d53430b1aa48724a6d45` |

Each row holds the arm, seed, measured seat and its faction, the final state hash, end turn,
result, VP, city and Scout counts, `rival_first_known` (turn each rival's first city entered
the seat's view) and `checkpoints`. `summary.json` holds every mean and interval below. The
intervals are percentile bootstraps over seeds, 10,000 resamples, generator seed 524.

The tables below are the unedited output of `analyze.py --md`. Differences are `off` minus
`on`.

## primary: 299 pairs (excluded seeds: 52561)

### Whole game

| Measure | Pairs | Sentry on | Sentry off | Off minus on | 95% interval | Pairs higher / lower with off |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| Scout-turns (turns x live Scouts) | 299 | 129.84 | 142.85 | +13.01 | +4.73 to +21.44 | 161 / 119 |
| Scout-turns ending in a skip order (%) | 299 | 19.43 | 11.91 | -7.52 | -9.60 to -5.41 | 81 / 188 |
| Scout-turns in a skip streak of 10+ turns (%) | 299 | 9.64 | 6.22 | -3.42 | -5.21 to -1.62 | 60 / 119 |
| Longest skip streak (turns) | 299 | 12.37 | 10.59 | -1.79 | -3.91 to +0.47 | 90 / 170 |
| Scouts owned over the game | 299 | 2.41 | 2.38 | -0.03 | -0.19 to +0.13 | 81 / 86 |
| Scouts lost | 299 | 2.14 | 2.04 | -0.10 | -0.26 to +0.06 | 79 / 98 |
| Rivals with a city ever seen (of 5) | 299 | 3.80 | 3.99 | +0.18 | +0.08 to +0.28 | 75 / 33 |
| Cities lost | 299 | 3.68 | 3.62 | -0.06 | -0.45 to +0.33 | 111 / 111 |
| Cities taken | 299 | 3.91 | 3.71 | -0.20 | -0.72 to +0.32 | 101 / 116 |
| Cities at the end | 299 | 5.12 | 5.01 | -0.11 | -0.72 to +0.52 | 99 / 101 |
| Eliminated (%) | 299 | 37.46 | 41.14 | +3.68 | -1.67 to +9.36 | 42 / 31 |
| Won (%) | 299 | 18.06 | 20.07 | +2.01 | -2.34 to +6.69 | 26 / 20 |
| Share of all VP at the end (%) | 299 | 17.12 | 16.57 | -0.56 | -2.26 to +1.12 | 107 / 117 |

### At fixed turns (pairs where the seat is alive in both games)

| Turn, measure | Pairs | Sentry on | Sentry off | Off minus on | 95% interval | Pairs higher / lower with off |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| 40: Map explored (%) | 271 | 16.16 | 18.63 | +2.47 | +2.03 to +2.93 | 171 / 24 |
| 40: Rivals with a known city (%) | 271 | 37.85 | 43.32 | +5.47 | +3.78 to +7.23 | 64 / 14 |
| 40: Rival cities known (%) | 271 | 24.38 | 29.92 | +5.53 | +4.20 to +7.01 | 103 / 27 |
| 40: Own cities | 271 | 2.54 | 2.57 | +0.03 | -0.04 to +0.11 | 33 / 22 |
| 80: Map explored (%) | 262 | 21.72 | 26.83 | +5.11 | +4.24 to +6.02 | 195 / 46 |
| 80: Rivals with a known city (%) | 262 | 57.42 | 65.73 | +8.30 | +5.41 to +11.27 | 97 / 36 |
| 80: Rival cities known (%) | 262 | 34.16 | 43.77 | +9.61 | +7.33 to +11.83 | 179 / 48 |
| 80: Own cities | 262 | 4.29 | 4.26 | -0.03 | -0.19 to +0.13 | 73 / 76 |
| 120: Map explored (%) | 257 | 25.40 | 31.02 | +5.62 | +4.52 to +6.73 | 190 / 57 |
| 120: Rivals with a known city (%) | 257 | 66.09 | 74.66 | +8.57 | +5.74 to +11.44 | 102 / 43 |
| 120: Rival cities known (%) | 257 | 39.86 | 49.13 | +9.27 | +6.69 to +11.86 | 167 / 78 |
| 120: Own cities | 257 | 5.33 | 5.29 | -0.04 | -0.27 to +0.19 | 90 / 94 |
| 160: Map explored (%) | 233 | 28.63 | 34.93 | +6.30 | +5.02 to +7.57 | 169 / 59 |
| 160: Rivals with a known city (%) | 233 | 69.83 | 79.45 | +9.62 | +6.40 to +12.93 | 100 / 39 |
| 160: Rival cities known (%) | 233 | 42.85 | 54.46 | +11.61 | +8.63 to +14.54 | 162 / 64 |
| 160: Own cities | 233 | 6.47 | 6.31 | -0.16 | -0.52 to +0.19 | 95 / 99 |
| 200: Map explored (%) | 161 | 33.16 | 39.19 | +6.03 | +4.38 to +7.67 | 113 / 43 |
| 200: Rivals with a known city (%) | 161 | 72.91 | 83.08 | +10.18 | +6.09 to +14.47 | 66 / 23 |
| 200: Rival cities known (%) | 161 | 46.66 | 58.35 | +11.69 | +7.94 to +15.51 | 100 / 51 |
| 200: Own cities | 161 | 7.78 | 7.58 | -0.20 | -0.81 to +0.39 | 69 / 71 |

### By faction of the measured seat

| Faction | Pairs | Parked share, sentry on (%) | Turn-120 explored, off minus on | Wins on | Wins off |
| --- | ---: | ---: | ---: | ---: | ---: |
| Athens | 29 | 9.26 | +5.70 | 6 | 10 |
| Aztecs | 28 | 11.79 | +5.02 | 2 | 3 |
| Byzantium | 29 | 9.13 | +2.78 | 6 | 9 |
| Celts | 20 | 10.03 | +7.54 | 8 | 8 |
| Egypt | 26 | 10.52 | +10.77 | 1 | 2 |
| Germany | 21 | 11.28 | +6.55 | 3 | 3 |
| India | 22 | 10.04 | +2.40 | 7 | 6 |
| Mongols | 32 | 3.21 | +6.23 | 2 | 2 |
| Rome | 26 | 8.42 | +6.61 | 3 | 0 |
| Sparta | 28 | 4.46 | +5.25 | 7 | 4 |
| Switzerland | 38 | 16.83 | +3.52 | 9 | 13 |

## heldout: 300 pairs (excluded seeds: none)

### Whole game

| Measure | Pairs | Sentry on | Sentry off | Off minus on | 95% interval | Pairs higher / lower with off |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| Scout-turns (turns x live Scouts) | 300 | 122.47 | 128.97 | +6.50 | -1.38 to +14.31 | 154 / 121 |
| Scout-turns ending in a skip order (%) | 300 | 18.25 | 10.50 | -7.75 | -9.78 to -5.76 | 72 / 201 |
| Scout-turns in a skip streak of 10+ turns (%) | 300 | 8.28 | 6.10 | -2.18 | -3.86 to -0.44 | 63 / 100 |
| Longest skip streak (turns) | 300 | 11.86 | 10.32 | -1.54 | -4.02 to +0.99 | 86 / 170 |
| Scouts owned over the game | 300 | 2.28 | 2.23 | -0.05 | -0.23 to +0.12 | 75 / 89 |
| Scouts lost | 300 | 2.04 | 1.91 | -0.13 | -0.31 to +0.05 | 75 / 102 |
| Rivals with a city ever seen (of 5) | 300 | 3.76 | 3.90 | +0.14 | +0.04 to +0.24 | 70 / 41 |
| Cities lost | 300 | 3.74 | 3.89 | +0.15 | -0.21 to +0.51 | 117 / 99 |
| Cities taken | 300 | 2.83 | 2.67 | -0.16 | -0.56 to +0.23 | 99 / 87 |
| Cities at the end | 300 | 3.84 | 3.78 | -0.06 | -0.59 to +0.47 | 95 / 93 |
| Eliminated (%) | 300 | 44.33 | 45.33 | +1.00 | -4.67 to +6.67 | 40 / 37 |
| Won (%) | 300 | 12.00 | 11.67 | -0.33 | -4.00 to +3.33 | 16 / 17 |
| Share of all VP at the end (%) | 300 | 14.03 | 13.56 | -0.47 | -2.07 to +1.12 | 101 / 123 |

### At fixed turns (pairs where the seat is alive in both games)

| Turn, measure | Pairs | Sentry on | Sentry off | Off minus on | 95% interval | Pairs higher / lower with off |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| 40: Map explored (%) | 271 | 15.80 | 17.69 | +1.89 | +1.50 to +2.31 | 157 / 30 |
| 40: Rivals with a known city (%) | 271 | 40.06 | 44.95 | +4.89 | +3.06 to +6.79 | 58 / 12 |
| 40: Rival cities known (%) | 271 | 25.91 | 30.22 | +4.32 | +2.93 to +5.74 | 94 / 33 |
| 40: Own cities | 271 | 2.48 | 2.48 | +0.00 | -0.06 to +0.06 | 25 / 19 |
| 80: Map explored (%) | 256 | 21.06 | 25.27 | +4.21 | +3.35 to +5.07 | 193 / 50 |
| 80: Rivals with a known city (%) | 256 | 59.64 | 65.11 | +5.48 | +2.53 to +8.40 | 89 / 42 |
| 80: Rival cities known (%) | 256 | 35.24 | 42.73 | +7.49 | +5.10 to +9.88 | 155 / 73 |
| 80: Own cities | 256 | 3.92 | 3.99 | +0.07 | -0.06 to +0.21 | 71 / 61 |
| 120: Map explored (%) | 252 | 24.77 | 30.13 | +5.36 | +4.21 to +6.55 | 179 / 64 |
| 120: Rivals with a known city (%) | 252 | 68.87 | 77.12 | +8.25 | +5.11 to +11.51 | 102 / 46 |
| 120: Rival cities known (%) | 252 | 41.29 | 50.42 | +9.13 | +6.37 to +11.84 | 164 / 75 |
| 120: Own cities | 252 | 4.85 | 4.97 | +0.12 | -0.08 to +0.33 | 100 / 76 |
| 160: Map explored (%) | 226 | 28.74 | 34.32 | +5.58 | +4.18 to +6.99 | 160 / 58 |
| 160: Rivals with a known city (%) | 226 | 74.68 | 81.48 | +6.80 | +3.41 to +10.10 | 86 / 46 |
| 160: Rival cities known (%) | 226 | 45.54 | 55.19 | +9.65 | +6.39 to +12.92 | 147 / 69 |
| 160: Own cities | 226 | 5.70 | 5.75 | +0.04 | -0.28 to +0.36 | 95 / 88 |
| 200: Map explored (%) | 154 | 34.52 | 38.89 | +4.37 | +2.50 to +6.28 | 104 / 45 |
| 200: Rivals with a known city (%) | 154 | 80.78 | 83.97 | +3.19 | -0.95 to +7.34 | 47 / 35 |
| 200: Rival cities known (%) | 154 | 53.06 | 59.51 | +6.44 | +1.93 to +10.97 | 81 / 65 |
| 200: Own cities | 154 | 6.62 | 6.21 | -0.41 | -1.01 to +0.18 | 58 / 66 |

### By faction of the measured seat

| Faction | Pairs | Parked share, sentry on (%) | Turn-120 explored, off minus on | Wins on | Wins off |
| --- | ---: | ---: | ---: | ---: | ---: |
| Athens | 23 | 7.35 | +4.37 | 2 | 2 |
| Aztecs | 21 | 3.73 | +7.06 | 2 | 3 |
| Byzantium | 27 | 6.08 | +3.34 | 2 | 4 |
| Celts | 31 | 12.43 | +6.94 | 11 | 10 |
| Egypt | 51 | 13.01 | +8.17 | 0 | 1 |
| Germany | 26 | 5.12 | +1.94 | 4 | 4 |
| India | 32 | 8.37 | +5.34 | 3 | 3 |
| Mongols | 23 | 9.70 | +8.50 | 2 | 2 |
| Rome | 23 | 2.70 | +3.25 | 3 | 3 |
| Sparta | 26 | 6.73 | +4.30 | 6 | 3 |
| Switzerland | 17 | 9.61 | +2.52 | 1 | 0 |

