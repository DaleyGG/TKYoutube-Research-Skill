---
name: video-research
description: Make a YouTube video end to end from competitor research. The user drops competitor videos into a local folder; Claude transcribes and measures each one and writes a very detailed, scene-by-scene breakdown of how its script is built and how it is edited; then sends ONE consolidated report on how each competitor channel works, with recommendations for the user's own channel, writes the script, makes the voice, plans and renders the video, and writes the SEO. Use when the user asks to research competitors, analyse a video's script or editing, copy a format (not the content) of a channel, or make a video from scratch with approval at every step.
---

# video-research

An approval-gated workflow for making a video that starts from **real reference videos the user supplies**.
It is channel-agnostic: nothing here belongs to a specific channel, style or editing tool.

```
A. RESEARCH        A1 Intake  ->  A2 Analyse every video of every channel (unattended)  ->  A3 ONE consolidated report
B. PRE-PRODUCTION  B1 Script (outline, then full)  ->  B2 Voice
C. PRODUCTION      C1 Edit plan  ->  C2 Storyboard  ->  C3 Segments  ->  C4 Full render
D. PUBLISH         D1 Title, description, tags  ->  D2 Thumbnail (optional)
```

Detailed instructions live in `steps/`. Read the step file **before** starting that step.

| Phase | File |
|---|---|
| A. Research | `steps/A-research.md` (the core of this skill: read it fully) |
| B1. Script | `steps/B1-script.md` |
| B2. Voice | `steps/B2-voice.md` |
| C. Production | `steps/C-production.md` |
| D. Publish | `steps/D-publish.md` |

Report templates are in `templates/`. Measuring tools are in `tools/` (see `README.md` for install).

## Where files live

Work happens in the **user's current project folder**, not inside the skill folder:

```
competitors/<channel name>/<video>.mp4     videos the user supplies (LOCAL ONLY, never committed)
analysis/<channel name>/<video slug>/      script.md, edit.md, raw/ (tool output), frames/
analysis/<channel name>/_channel.md        pattern summary for one competitor channel
analysis/REPORT.md                         the consolidated report (all channels + recommendations)
videos/<video name>/                       script/, voice/, work/, storyboard/, output/, seo/, status.md
```

Tell the user to keep `competitors/` and `analysis/` out of git (a `.gitignore` snippet is in `README.md`).
Competitor videos and the quotes inside the analyses belong to someone else: they stay on the user's machine.

## Rules that always apply

1. **Ask before each step, approve after.** Before a step, say what you are about to do and wait for a yes. After it,
   send the result and **stop**. Do not start the next step until the user approves. (Step B1 has two gates: outline, then script.)
   Exception: in phase A the analysis of all videos runs without stops; the user reviews the one consolidated report.
2. **Start anywhere.** The user may already have a topic, a script or a voice. Skip what they have and write
   "skipped (user supplied)" in `status.md`.
3. **Specific beats general.** Research output must be concrete: timestamps, verbatim lines, exact on-screen text,
   measured numbers. "Fast-paced editing with engaging visuals" is a failure; "14 cuts in the first 30 s, median shot 1.8 s,
   white 96 px sans-serif caption centred at 70% height, pop-in 6 frames" is the target.
4. **Never invent.** Facts, numbers, quotes and images in the new script need a source. View counts or dates of
   competitor videos are only written if actually read. If you cannot tell something from the video, write
   "not determinable" and say why.
5. **Report honestly what was and was not checked.** Claude cannot hear audio: loudness and silence are measured,
   music and sound effects are only inferred from measurements, and the analysis must say so. Say which frames you looked at.
6. **Learn structure, never copy content.** Reuse patterns (hook type, section order, pacing, visual system), never a
   competitor's sentences, characters, footage or story verbatim.
7. **Ask before installing anything or spending money** (paid TTS characters, paid APIs). Say whether it costs.
   If a skill or tool the step needs is not installed (for example a video-rendering skill), tell the user which one and
   ask them to install it. Do not improvise a replacement silently.
8. **Competitor files are read-only and local.** Never move, edit, upload or delete the user's competitor videos.
9. **Language.** Talk to the user in the language they use. Write the analysis files in the user's language too, but keep
   quoted lines in the video's original language.
10. **Corrections become rules.** When the user corrects something, record it in `videos/<name>/status.md` (this video) or
    in `analysis/_notes.md` (all videos) so the next session does not repeat the mistake.
11. **Continuity.** At the start of a session, read `videos/<name>/status.md` and continue exactly where it stopped.
