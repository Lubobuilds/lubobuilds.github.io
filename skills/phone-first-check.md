---
name: phone-first-check
description: Tests a web page or game at phone size and fixes what breaks. Use after any change to layout, before a release, or when someone says it looks wrong on their phone.
---

# Phone first check

Open the page at 360 by 800 and at 390 by 844. Do every step in both.

1. **Sideways scroll.** Compare the page width with the screen width. Any difference is a bug. Find the element that sticks out.
2. **Thumbs.** Buttons and links that matter are at least 44 pixels tall and do not touch each other.
3. **Text.** Body text is 16 pixels or more. Nothing is cut, nothing overlaps.
4. **Forms.** Tap each field. The keyboard must not cover the field or the button under it.
5. **Hover.** Anything that only appears on hover does not exist on a phone. Give it a tap.
6. **Turn it sideways.** The main button is still reachable.
7. **Longest words.** Switch to the language with the longest words, or paste a long name.

Take a screenshot before and after each fix. Report the screen sizes you tested and say that a real phone was not tested, unless it was.
