---
name: browser-game-release
description: Ship a browser game to itch.io, Game Jolt and web portals. Covers the offline version, the zip, page texts, images and the order of submission. Use when the game has passed QA.
---

# Releasing a browser game

## Build
1. `python make_pwa.py <game_dir> --name "Full Name" --short "Short" --icon icon.png` makes it work offline and install on a phone. Run it again after every change, because the cache version is a hash of the files.
2. `python check_pwa.py <game_dir>` turns the network off and reloads the game.
3. Zip the release files with `index.html` at the root of the archive.

## Page
- One line that says what the player does, not what the game "is about".
- Five or six fresh screenshots from this version. Old ones make people leave.
- Say which parts were made with AI. Many sites ask, and players do too.
- Count things before you write them. "57 countries" must mean 57 you can play.

## Order that worked for me
1. itch.io and Game Jolt first. You can update them at any time.
2. Ask a few people to play to the end. Fix what confused them.
3. Then submit to curated portals. They judge the first screen, and some do not accept a second try.

## Before you submit to a portal
- Read its current rules that same day. They change.
- Open the game in a small window, the way the portal shows it.
- No outside ads and no links that break its rules.

## After
Write a short changelog, answer every comment and note what each portal said.
