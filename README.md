# Sezzle Sidekick

A cozy pay-over-time story: adopt a pet, work shifts on Maple Row and make four calm payments. Now in 3D.

## Play

| File | What it is |
| --- | --- |
| `index.html` | The 3D game. One offline file (about 13.5 MB) with models, fonts, music and effects inside. Double-click to open it on a computer, or open it in a phone browser. |
| `index-2d.html` | The original 2D game, unchanged. |

Both share the same saved game in the same browser. If a device cannot show 3D, `index.html` falls back to the 2D look by itself. Add `?2d` to the address to force it. Room rugs are new in 3D, so playing in 2D resets the chosen rug to the default one.

## How the 3D version is made

All prices, payments, scoring, story text and base game rules come from `index-2d.html`. The 3D layer in `3d/src` sits on top of it and replaces only what is drawn and heard, so a change to the game logic belongs in `index-2d.html`, followed by a rebuild.

| Folder | Contents |
| --- | --- |
| `3d/src` | Scenes, cameras, character animation, minigame views, audio player (three.js) |
| `3d/models` | Python scripts that model every object. Blender (`bpy`) handles lettering and outlines. |
| `3d/assets` | The generated model packs |
| `3d/audio` | Scripts that compose the soundtrack and mix the effects, plus source recordings and results |

### Adaptive shifts

`3d/src/difficulty.js` makes the three shifts speed up for players who do well. Clean play raises the level (1 to 5), mistakes lower it, and level 1 is exactly the original difficulty. Each job remembers its level between shifts. Shift pay limits and story pay are unchanged (tips, below, come on top), the Quick Shift never speeds up, and Settings has a switch to turn it off. The numbers to tune are in `FEEL` at the top of the file.

`3d/src/guards.js` holds fixes for rare freezes and timing slips in the original shifts.

### Tips, bond, moments and decorating

These exist in the 3D version only. The 2D fallback keeps their save data but does not show them.

- `extras.js`: tips at levels 4 and 5 (up to $8 a shift, plus the moment bonuses), a prize outfit the first time each job reaches level 5, three daily goals, and the pet bond that unlocks four tricks and two outfits. During the story, tips become bond points instead of cash so the payment plan stays balanced. Bond steps are in `STEPS`, goals in `POOL`; tip rates are `TIP` in `difficulty.js`.
- `moments.js`: one surprise per shift that only ever adds a bonus. Rocky races for a bone in Park Fetch, Delivery Dash has rain and night rides, and a VIP visits Café Rush. The Quick Shift has none.
- `decor.js`: drag and turn furniture, and take a framed photo of the room. `floor.js` holds the furniture footprints and the pet's path around them.

Additions beyond the 2D game: 17 extra shop items for the pet and the room, bought with the same wallet as the original ones.

### Rebuild

```sh
# the page
cd 3d && npm install && node build.mjs

# models (only after editing 3d/models)
pip install bpy numpy scipy scikit-image fast-simplification trimesh embreex pillow
python 3d/models/build.py            # or name packs: python 3d/models/build.py pets home

# audio (only after editing 3d/audio)
pip install numpy scipy tinysoundfont soundfile        # also needs ffmpeg
SF=/path/to/MuseScore_General.sf3 python 3d/audio/music.py
SF=/path/to/MuseScore_General.sf3 python 3d/audio/sfx.py
```

## Credits and licences

- [three.js](https://threejs.org), [fflate](https://github.com/101arrowz/fflate): MIT
- Fredoka and Nunito fonts: SIL Open Font License (texts in `3d/fonts`)
- MuseScore_General SoundFont, used to render the instruments: MIT
- Recorded sounds, all CC0: cat mews and purr by Kerzoven, kitten mew by AntumDeluge and a dog bark from pauliuw's "Dog sounds" (OpenGameArt); coins, book, cloth, door, glass and drop sounds from Kenney's RPG Audio and Interface Sounds
- All 3D models and the music were made for this game
