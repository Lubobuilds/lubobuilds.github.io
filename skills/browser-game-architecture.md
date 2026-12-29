---
name: browser-game-architecture
description: How to structure a small browser game with no build step, so it opens by double click, saves safely and can be tested by bots. Use when starting a game or adding a mechanic to one.
---

# Browser game architecture

## Files
- `index.html` holds the markup, the CSS and the game code. No bundler.
- Large data (maps, names, translations) goes in separate plain `.js` files.
- `release.txt` lists the files that ship. Everything else in the folder is a work file.

The game must open by double click and must also run from a zip on itch.io.

## State and turns
- Keep the whole match in one object, `G`, that survives `JSON.stringify`. Anything outside it is lost on reload.
- One turn is one function, `step()`: apply decisions, update numbers, create events, check for an ending, render.
- Buttons call `() => step()`, never `step` directly. That way a later wrapper still runs.

## Adding a mechanic without breaking old ones
```js
{ const step0 = step; step = function () { const r = step0(); myMechanic(); return r } }
```
Checklist:
1. New state lives in `G`, with defaults for old saves.
2. New text goes through the translation table as whole phrases, not glued pieces.
3. The test bot knows how to play the mechanic.
4. Every game mode is run again.

## Saves
- One storage key per mode.
- Save on `visibilitychange`, on `pagehide` and before a new game.
- On load, fill in missing fields. A save from the last version must still open.

## Phones
- Check 360 px and 393 px widths.
- Popups scroll inside themselves, not the page.
- Leave room for longer translations. Spanish often needs about a third more space.
