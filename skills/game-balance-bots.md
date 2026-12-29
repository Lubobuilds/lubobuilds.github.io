---
name: game-balance-bots
description: Test the balance of a browser game by letting bots play many full matches, then read the results. Use after any change to rules or numbers, and before a release.
---

# Balance testing with bots

## Setup
1. Make a test copy with a hook, so the bot can reach the game's inner functions. The released game never has it.
   `python make_test_copy.py <game_dir> <test_dir> --after '<regex of the start line>' --offset 2`
2. Write the bot as one JS function: `(function(cfg){ ... return out })`.

## What the bot needs
- Three strategies at least: `smart` (takes the advised option), `passive` (always the first option), `random`.
- It returns `cfg`, `end` (`{t: ending, m: turn}` or null), `errs`, `log` (key numbers for each turn) and `res` (`{score, won}`).
- It reports the first `NaN` it meets as `nanAt`.

## Run
```
python run_battery.py --game <test_dir>/index.html --bot bot.js --configs configs.json --out res.json --workers 3
python analyze_battery.py res.json --metric approval
```
Configs are a list of objects. `grp` is the game mode, `strat` is the strategy. Cover every mode.

## Reading the result
These are starting targets for a strategy game. Adjust them to yours.

| What | Target | If it misses |
|---|---|---|
| JS errors, NaN | 0 | fix before anything else |
| Smart wins | 70 to 90% | under 60% is too hard, over 95% is dull |
| Passive wins | 10 to 35% | over 50% means decisions do not matter |
| Decisions per turn | 2 to 3 | over 4 is tiring |
| Swing of the main number | 15 to 30 points | under 8 means nothing happens |

## Report
A table of mode by strategy with wins, endings and errors. Then three to five findings: what is unfair, dull or broken, and the change you suggest. Run everything again after the change.
