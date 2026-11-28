# Phase C: Production

Inputs: approved `script/script.md`, `voice/voice.mp3` + `voice/words.json`, and the **edit blueprint** in
`analysis/REPORT.md` (section 5.3). The look of the video comes from that blueprint, not from invention.

## Tooling: ask what the user edits with

Ask which route they use, then work in it:

| Route | What Claude produces | Needs |
|---|---|---|
| **Code (Remotion, React)** | A Remotion project that renders the video | Node.js, ffmpeg, and a Remotion skill/best-practices skill installed by the user |
| **Editor project** (CapCut, Premiere, DaVinci, Final Cut) | Scene-by-scene edit plan, asset list, caption text, timings (EDL/SRT if useful); the user assembles | The user's editor |
| **Other** | Whatever the user names | Ask |

If the route needs a skill, plugin or tool that is missing (for example a Remotion skill), **stop and tell the user which one
to install and where to find it**, then wait. Do not install it without their yes and do not write the code without it.

## The seven steps (code route; for editor routes, C3-C4 are done by the user from your plan)

**C1. Check the voice against the script.** Compare `voice/words.json` with the script text. Missing or extra sentences,
reordered paragraphs or more than about 5% of words different: **stop** and send a table of differences.

**C2. Edit plan** -> `work/edit-plan.md` (gate). Divide the voice into scenes using the blueprint's cut rate and shot-type mix.
For every scene: time range, spoken line, shot type, what is on screen, on-screen text (only words the voice says),
images or footage needed, character pose (if any), motion, transition, sound effects (few). Also list:
**images and footage to source** (with licence), facts to double-check, open questions. Send and **stop**.

**C3. Storyboard** (after the plan is approved). Build the scenes for real (code route) and export still frames,
roughly one image per scene or per 1-2 minutes of video. Self-check each still: text not clipped or overlapping, text
large enough for a phone, nothing on screen that the voice does not say, subject placed as the blueprint says.
Send the storyboard and **stop**. Do not render until the user approves it.

**C4. Render in segments** of at most 2 minutes, cut at real pauses in the voice; first and last frame of every segment
is a plain cut so the files join cleanly. Look at actual frames before sending; say you have not heard the audio.
Send each segment and **stop**. Never delete an older render before the new one exists.

**C5. Full render** in one pass from the project (not by concatenating the segments). Check duration, resolution,
fps, loudness and the places where segments met. Send and **stop**.

## Sourcing images and footage

Missing logo, photo, person, chart or screenshot: search the web, preferring sources that state a licence (Wikimedia
Commons, official press kits, government sites). Download to a temp folder **outside the project**, show the user the
image with **source, licence and size**, and only after they approve move it into the project's assets and record the
source and licence in `assets/SOURCES.md`. Never fake an image. CC BY / CC BY-SA images need a credit in the video
description (see D1).

## Defaults to keep unless the blueprint says otherwise

- On-screen text only from words the voice speaks; script notes never appear on screen.
- Text appears about 0.5 s before the word and stays at least 2 s; size readable on a phone at 1080p.
- Sound effects sparingly (a few per 20 s), no whoosh on every cut. No music unless the user asks for it.
- Keep a log of every user correction in `videos/<name>/status.md`.
