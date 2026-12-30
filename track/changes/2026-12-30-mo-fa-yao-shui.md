---
title: Add 給你一瓶魔法藥水
goal: 告五人's 給你一瓶魔法藥水 as a song in Pocket: a full score and seven 4-bar lessons
stage: Done 1
outcome: Full score (106 bars) and seven lessons at the end of Sixteenth Notes, with Play with song
risk: Low, only new pattern files, their notes and the generated lists; no app code
started: 2026-12-30
completed: 2026-12-30
boxes: song, songs, score
---
## What you asked for
add this song to the drum app https://youtu.be/9_olEq_0FLA

## Build 1
Read the drum score from the video bar by bar (its repeats written out, 106 bars), checked the cursor sits in the middle of every bar at a steady 99 BPM (bar 1 at 5.59 s), and wrote it with `tools/gei-ni-yi-ping-mo-fa-yao-shui.py`. Seven lessons of four bars in a row come from `tools/gei-ni-yi-ping-mo-fa-yao-shui-lessons.py`: intro, verse floor-tom groove, chorus fill and stop, interlude fill, bridge, last-chorus tom fill and ending. add-song.py put the song at the end of Sixteenth Notes (Mandopop), with its share card; the song and lesson notes are written and the chapter intro now names it. In a scratch copy the score draws, and Play with song plays the recording as sound only, in step with the cursor.

## Done means
Sixteenth Notes ends with 給你一瓶魔法藥水: seven lessons and a full score that plays along with the recording.

## Subtasks
- [x] Read the score and the timing from the video
- [x] Full score and seven lessons
- [x] add-song.py, teaching notes, chapter intro
- [x] Checked in a scratch copy

## Files changed
- `tools/gei-ni-yi-ping-mo-fa-yao-shui.py`, `tools/gei-ni-yi-ping-mo-fa-yao-shui-lessons.py`, `tools/songs/gei-ni-yi-ping-mo-fa-yao-shui.json`: build the song
- `patterns/s67a…s67h-gei-ni-yi-ping-mo-fa-yao-shui-*.json`: the lessons and full score
- `patterns/index.json`, `data/catalog.json`, `README.md`, `docs/song-research.md`, `sw.js`: the song in the course (add-song.py)
- `data/lesson-notes.json`, `docs/course-notes.md`: teaching notes
- `share/gei-ni-yi-ping-mo-fa-yao-shui.*`: share card

## What happened
The video's score is easy to read and the tempo never moves, so the sync is one start time. A few busy fills (bars 99 and 103) are written as close as the video shows them; the roll in bar 2 is a buzz on the snare and high tom.

## Before and after
Before: Sixteenth Notes ended with Numb.
After: it ends with 給你一瓶魔法藥水, seven lessons and a full score.

## How to try it
Start: `python3.13 ~/Documents/Projects/apps/drum-mo-fa-yao-shui/tools/serve.py 8193`, then open http://localhost:8193/#/p/gei-ni-yi-ping-mo-fa-yao-shui-full
1. The full score opens: 106 bars, starting with snare and kick hits
2. Turn on Play with song and press Play: the recording plays as sound only and the cursor keeps step
3. In the side list, open 5.13a Intro to 5.13g Ending: four bars each
Before: ![Before](../pictures/mo-fa-yao-shui-before.jpg)
After: ![After](../pictures/mo-fa-yao-shui-after.jpg)
