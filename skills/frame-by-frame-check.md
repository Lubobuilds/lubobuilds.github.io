---
name: frame-by-frame-check
description: Review a rendered video before posting by turning it into a sheet of frames, then checking picture, text and sound. Use after every render, whether the video came from code, an editor or a generator.
---

# Check the video before you post it

A render that finished without errors can still look broken.

## Make the sheet
Take about 20 frames, evenly spaced, and tile them into one image:
```
ffmpeg -i in.mp4 -vf "fps=20/DURATION,scale=290:-2,tile=7x3" -frames:v 1 sheet.jpg
```
Replace DURATION with the length in seconds.

## Look at every frame
- Is any word cut off, covered or too small to read on a phone?
- Is there a popup, cursor or menu you did not mean to show?
- Do hands, faces and object shapes stay the same from shot to shot?
- Does the first frame already show something worth stopping for?
- Is every number on screen true?

## Listen
```
ffmpeg -i in.mp4 -af ebur128=peak=true -f null -
```
Aim for about -14 LUFS, peaks under -1 dB. Then play it once with your own ears. A meter cannot tell you the music is annoying.

## Fix and repeat
List the problems by time code, fix them, render again, make a new sheet. Stop when a full pass finds nothing.
