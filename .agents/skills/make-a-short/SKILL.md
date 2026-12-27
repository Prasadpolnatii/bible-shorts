---
name: make-a-short
description: Make a new @CalledtoServe Bible Short from idea to finished 4K film (concept, facts, script, voice, 3D sets, map, camera, titles, music, preview, 4K render, texts). Use when the user asks for a new video, a new concept, a preview or a 4K render.
---

# Make a Short

Read `AGENTS.md` first: its rules decide. If there is a brief for the film (`*-prompt-for-Codex.md`), read it to the end: story, facts, words,
shots and gates are then already decided. Work through these steps in order.

## 1. Idea
Find a real thing millions know, and a true, little-known link from it to the Bible (or, if the user orders plain history, a true story hardly anybody knows). Test it with four questions: Does the first
picture stop a thumb? Is the link true? Is there a journey for a map? What single picture idea carries the whole film? Do not repeat a
story, a map style or a main effect of the films in this repository.

## 2. Facts
Collect sources for every claim before you write the script. Note what is certain, disputed or our own picture. A weak main claim
means a new idea.

## 3. Script and clock
- `bash tools/new_film.sh NAME` copies the newest film under a new name.
- Write short spoken sentences, about 2.3 words a second, then the hooks. Put moments and lines into `src/score.json`.
- Make a table: time, camera, hook, transition. No gap over 5 seconds.

## 4. Voice
Passages of two or three sentences into `audio/casting.json`, about 30 takes of each on GitHub's computers, choose the calmest clear take
(`audio/narrate.py`), then `score.py` and `voice.py`. Never stretch or hurry him. Check that every word is heard and `checks/natural.py`
passes. The film's clock follows the voice; the cameras keep the clock of the stage.

## 5. Map and sets
Real heights, coasts and rivers (`map/build_map.py`), in a style no film here has used. Then one header per set in `lens/`. Look at
photographs of the real thing first. Reuse `hand.h`, `folk.h`, `flora.h`, `matter.h`.

## 6. Camera and transitions
In `lens/shots.h`. Every shot moves with a purpose: through, under, inside, straight down, stopped time. Every change of scene is an
idea: one thing becomes another. Take stills every second and look at all of them.

## 7. Words and sound
Titles and captions in `src/Words.tsx`; then `audio/soundtrack.py`: a theme that travels with the story, an effect for every visible
event, silence before the biggest moment. The voice is always on top.

## 8. Preview
Whole film small first, fix, then 1080p on GitHub with `"computers": 10`. Run all checks. Look at it. Send it with title, description
and tags for YouTube and Instagram. **Stop and wait for approval.**

## 9. 4K
After approval: true-size cut-outs of 8 to 10 moments, fix what shows, then `"width": 2160, "pieces": 120`. Tell the user the ready
time in IST. Fetch while it runs. When nothing is waiting, `tools/render.py halves RUN` gives the last slow pieces to free computers.
Join, check, compare with the preview, deliver.

## 10. Finish
README with facts and sources, texts, full script, commit. Then delete only this render's stored pieces: `scripts/clean_github.sh RUN`.
