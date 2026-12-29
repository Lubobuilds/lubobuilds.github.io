---
name: browser-game-qa
description: Final check of a browser game the way a real player meets it. Covers every mode, rare endings, phone layout, languages, saves and speed. Use before each release.
---

# QA before release

Bots find crashes. This pass finds what a person would complain about.

1. **Every mode, by clicks.** Start from the menu and play at least 24 turns with real clicks. Watch for dead buttons and popups that will not close.
2. **Rare endings.** Set the state by hand through the test hook: win, loss, bankruptcy, the end of a scenario. Each one shows the right screen and the next game starts clean.
3. **First visit.** Clear storage and open the game in a small window, about 770 by 400. Can a stranger start playing with one click? Is the best looking thing visible at once?
4. **Layout.** Run `qa_overflow.py` on widths 360 and 393 in every language. Then look at the screenshots yourself, because the script cannot see one window covering another.
5. **Language.** Open the game in a browser set to another language. It should start in the language you chose as default, with no leftovers in hints, placeholders or labels.
6. **Saves.** Start two modes, reload, continue each one. Open a save from the last version.
7. **Speed.** Play a long match. A turn stays under 50 ms and storage stays under 1 MB.

Report a table of check and result, then what was fixed. After a fix, repeat the checks it touches.
