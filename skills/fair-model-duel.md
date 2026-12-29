---
name: fair-model-duel
description: Compare two AI models on the same task without fooling yourself or your readers. Covers the prompt, the count of fixes, the labels and the write-up. Use before publishing any "model A vs model B" result.
---

# A fair duel between two models

## Before
- Write one prompt. Both models get the same text, the same files and the same tools.
- Decide what you will judge before you see any output. Three things at most.
- Decide how many follow-up fixes each side gets. Same number for both.

## During
Keep a small log for each side:
- the exact model name and mode, as the app shows it
- time taken
- number of follow-up messages
- what broke

## After
- Show both results the same way: same size, same length, same moment of the task.
- Label each result with the tool that really made it. If a third tool drew the picture, that name goes on the label.
- Judge with the labels hidden if you can. Ask someone else to pick.
- One task is one example. Write "on this task", not "is better".

## Do not publish if
- one side got a better prompt or an extra try
- you cannot name the model that made a clip
- you changed the output by hand and do not say so
