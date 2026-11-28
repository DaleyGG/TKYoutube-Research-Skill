# Phase A: Research from the user's competitor videos

The user collects competitor videos and puts them in `competitors/<channel name>/`. Your job is to take each video apart
so precisely that someone could rebuild its **script structure** and its **edit** from your notes alone, then combine
all videos of all channels into one report with recommendations for the user's own channel.

Claude does the whole analysis **by itself, for every video of every channel**, and sends the user **one consolidated
report**: how each competitor channel makes its videos, how they compare, and what the user should do for their own
channel. There are no approval stops between videos or between channels.

```
A1 Intake       one short check with the user (topic, own channel, anything to know)   gate: user says go
A2 Analysis     all videos, all channels, unattended (working notes per video)          no gate
A3 Report       ONE report: each channel, comparison, recommendations for the user      gate: user reviews
```

Optional, only if the user asks: keyword and competitor discovery with `yt-dlp` (see the end of this file).

---

## A1. Intake

1. List `competitors/*/*` (video files only: mp4, mkv, mov, webm). For each: channel folder name, file name, size.
   Never touch folders outside `competitors/`.
2. Run `ffprobe` on each (the tool does this) and print one table: channel · file · duration · resolution · fps · has audio.
   Flag problems: no audio track, tiny resolution (under 480p makes on-screen text unreadable), vertical vs horizontal.
3. Ask the user, in **one** message (this is the only question stop before the report):
   - Their **own channel**: niche, language, audience, tone, what they can produce (characters, voice, tools, budget), and the
     **topic / niche** and target length and format (long, Shorts) of the next video. The recommendations are written for this channel.
   - Anything they already know about each video: why they picked it, which part they like most (hook, humour, visuals).
   - Whether the language is the same as the new video's language.
   - Estimated work: transcription time (large model on CPU is roughly real-time or faster), number of frames you will look at.
4. Wait for **"go"**. Then run A2 to the end without stopping. Create `analysis/<channel>/<video slug>/` for each video. The slug is the file name, lowercase, hyphens.

Mention if the same video appears twice, or if a channel has only one video (a "pattern" from one sample is weak: say so later).

## A2. Per-video deep analysis

Analyse **every video of every channel, one after another, without asking for approval in between**. Finish a video
completely (A2.1-A2.3) before the next. The per-video files are **working notes**: they are the evidence behind the
report and stay available in `analysis/`, but they are not sent to the user one by one. If something blocks a video
(corrupt file, no audio, unreadable text), note it in that video's file, carry on with the others, and list it in the report.

### A2.1 Measure (tools do the counting, you do the reading)

For each video, with `SKILL_DIR` = this skill's folder:

```
python SKILL_DIR/tools/transcribe.py  competitors/<ch>/<v>.mp4  analysis/<ch>/<slug>/raw/transcript.json  [lang]
python SKILL_DIR/tools/script_stats.py analysis/<ch>/<slug>/raw/transcript.json analysis/<ch>/<slug>/raw/script_stats.md
python SKILL_DIR/tools/analyze_video.py competitors/<ch>/<v>.mp4 analysis/<ch>/<slug>/raw
```

This gives: word-level transcript, words per minute, sentence stats, every detected cut, a key frame for each scene
(plus a frame every 6 s inside long scenes), contact sheets, dominant colours, loudness, silences.
Keep the headline numbers (cuts per minute, words per minute) for the report.

If `scenes.json` looks wrong (far too many cuts because of animated text or a screen recording, or too few because of
dissolves), rerun `analyze_video.py` with another `--threshold` (0.15 for soft cuts, 0.45 for noisy footage) and say so.

### A2.2 Write `script.md`: how the script is built

Use `templates/video-analysis.md` (Part 1). Fill **every** section. Read the transcript completely, not just the opening.
Quote verbatim lines with their timestamp. Required content:

**1. Identity.** Title (from file name or what the video says), channel, duration, language, words, words/min, who speaks
(host, narrator, character voices), one-sentence premise, the **promise** made to the viewer and where it is paid off.

**2. Hook, first 30 s, word for word.** Paste the exact opening lines with timestamps. Then:
- Hook type (cold-open question, shocking number, bold claim, story-in-medias-res, warning, demonstration, "what if").
- Seconds until the **topic** is stated; seconds until the first **payoff / surprise**.
- What the hook promises, what it withholds (the open loop), and the **first re-hook** (the next line that restarts curiosity).
- What the viewer would see during the hook (link to `edit.md`).

**3. Beat-by-beat table (the whole video, no gaps).** One row per narrative beat. A beat is a unit of one idea; aim for
8-15 beats for a 10-minute video, more for longer. Every second of runtime belongs to exactly one beat.

| # | Time | Dur | Words | Function | What is said (paraphrase + the one line worth quoting) | Retention device | Transition out |
|---|---|---|---|---|---|---|---|

- *Function* uses this vocabulary: hook · re-hook · context · claim · example · evidence · counter-point · twist ·
  escalation · analogy · recap · transition · CTA · outro.
- *Retention device*: open loop opened / closed (say which), question to the viewer, number reveal, "but", list countdown,
  tease of what comes next, humour beat, change of perspective, cliffhanger, pattern interrupt.
- *Transition out*: the exact bridging line into the next beat.

**4. Open loops ledger.** Every promise or question the video plants and where it is answered:

| Opened at | Loop (what the viewer wants to know) | Closed at | Gap |
|---|---|---|---|

Loops never closed, or closed instantly, are findings too.

**5. Rhythm and sentence craft** (start from `script_stats.md`, then interpret):
words/min overall and per minute (where it speeds up or slows down and why); sentence length mean/shortest/longest;
how often a question, a direct "you", a number, a joke; how short punchy sentences are placed relative to long ones;
signature phrases and repeated sentence openers (quote them); transition phrases ("but here's the thing"); register
(formal / casual / slang), person and tense, humour style (self-deprecating, deadpan, sarcastic), use of swearing or caps.

**6. Evidence and claims.** Table of every factual claim or number spoken: time · claim · how it is supported on screen
(source shown, chart, none) · verbatim source name if spoken. Note how often they cite and how they phrase uncertainty.

**7. Persuasion and emotion curve.** Per minute: dominant emotion (curiosity, tension, humour, outrage, awe, relief),
stakes level 1-5, and what changes it. Mark the high point and the lowest-energy stretch.

**8. Calls to action.** Every CTA: time, exact words, type (subscribe, like, comment bait, link, sponsor, next video),
how it is framed (apology, joke, value-first). Count them and give the share of runtime they take.

**9. Ending.** Last 30 s verbatim, how the closing ties back to the hook, whether there is an end-screen setup line.

**10. Keyword behaviour** (only if the topic's main keyword is known): in the first 30 s? times mentioned? in the title?

**11. Skeleton.** Reduce the video to a reusable skeleton as **percentages of runtime**:
`Hook 0-4% · Context 4-12% · Claim A 12-30% · ...`, each with its function and device. This is what A3 compares.

**12. What works, what doesn't, what is unclear.** Three short lists with a reason each.

### A2.3 Write `edit.md`: how the video is edited

Use `templates/video-analysis.md` (Part 2). **Look at the frames**: open every contact sheet in `raw/sheets/`
(use the Read tool on the image). Open individual `raw/frames/*.jpg` whenever you need to read text or check a detail.
Do not describe a scene you did not look at. State at the top which sheets and how many frames you viewed.

**1. Format.** Resolution, aspect, fps, safe-area use, letterboxing, watermark or corner bug position.

**2. Cut rhythm (from `summary.md`).** Cuts per minute overall and per minute; shot-length mean/median/min/max and
distribution; cut rate in the first 30 s versus the middle versus the last minute; whether cuts follow the voice
(on sentence ends, on keywords) or are independent of it (check 5-10 cuts against the transcript timestamps and say what you found).

**3. Scene-by-scene table, every scene, no sampling.** One row for each scene in `scenes.json`; for a long scene add
a row for the changes inside it (new text appears, zoom starts, element enters).

| Scene | Time | Dur | Shot type | What is on screen | On-screen text (exact) | Text treatment | Motion / camera | Transition in | Narration at this moment |
|---|---|---|---|---|---|---|---|---|---|

- *Shot type* vocabulary: talking head · character / mascot · cartoon scene · stock footage · archival photo ·
  screen recording · web page screenshot · social post screenshot · chart / graph · map · infographic · text on plain
  background · logo / brand card · b-roll · AI-generated image · 3D · title card · end screen.
- *What is on screen*: concrete, spatial (left / right / centre, foreground / background), count of elements, who is
  in frame and doing what, expression or pose.
- *On-screen text (exact)*: copy it character for character, including emoji and capitalisation. Say if it is a full
  caption of the narration, a keyword only, a number, a label.
- *Text treatment*: font family guess (serif / sans / hand-written / condensed / monospace), weight, approximate size
  (as % of frame height), colour (hex from `palette.json` or by eye), outline / shadow / box, position, how it enters
  and leaves (pop, fade, slide, typewriter, word-by-word highlight).
- *Motion / camera*: static, slow zoom in/out (direction), pan, parallax, shake, Ken Burns on stills, animated
  characters (idle bob, blink, lip sync), kinetic elements, speed.
- *Transition in*: hard cut, dissolve, swipe, zoom-through, glitch, whip, flash, none.
- *Narration at this moment*: the words spoken, so the link between voice and image is explicit.

Work through the sheets in order; a 10-minute video usually has 100-250 scenes. That is the job: do every scene, even
for very long videos, without stopping to ask. If the run will be long, say so once at A1 (estimated number of scenes
and frames) so the user knows what to expect.

**4. Visual system.**
- Palette: the dominant colours from `palette.json`, plus accent colours you see (hex), and where each is used
  (background, text, highlight, character).
- Typography inventory: every distinct font style, where used, size, colour, effect.
- Layout grid: where the subject sits, text zones, margins, how much empty space.
- Recurring components: captions, lower-thirds, number counters, "source" tags, arrows, highlights, icons, progress bars,
  chapter cards. Describe each so it could be rebuilt (shape, colour, size, animation).
- Characters: style (2D / 3D / sticker / real person), how many, how often the pose changes, where they stand, how
  they react to the narration.
- Imagery: where images come from (stock, archive, screenshots, AI), how they are cropped, framed, shadowed, animated.
- Data graphics: chart types, how numbers count up, how a map or timeline is revealed, colour coding.

**5. Motion language.** Standard entrance and exit for text and images (name them and the approximate duration in
frames or seconds), easing feel (snappy / floaty), zoom habits, how often something moves per second, shake or flash
effects, pattern interrupts (sudden zoom, freeze, colour flip) and where they land in the script.

**6. Sound (measured, not heard).** From `loudness.json`: integrated LUFS, loudness range, true peak; whether the level
is steady or shifts at section boundaries; whether silences exist (a bed of music or room tone is likely when there are
almost none) . You cannot hear the video, so **never state that there is music or specific sound effects as fact**. Write
"loudness suggests a continuous bed" and ask the user to confirm by ear. If the user has listened, record their notes.

**7. Branding and structure.** Intro (length, content), outro / end screen, logo placement, recurring sting or card,
sponsor segment look, chapter markers on screen.

**8. Pacing map.** Per minute: one line on how the visuals change (e.g. "1:00-2:00: 11 cuts, mostly character + caption,
two chart reveals, zoom-ins on every number"). Mark where visuals speed up or slow down relative to the script's beats
(link to the `script.md` beat numbers).

**9. Recreation notes.** A checklist of components and effects someone would build to recreate this look in an editor or
in code (name each: "number counter with green flash", "polaroid photo with 3° tilt and drop shadow", "hand-drawn arrow
that draws in over 12 frames"), with approximate parameters. Mark each as **easy / medium / hard**.

**10. What works, what doesn't, what is unclear** (same format as in `script.md`).

### A2.4 Self-check before reporting

When all videos are done, before writing the report: confirm every video has `script.md` and `edit.md` filled in
(no empty sections, every scene row present), the numbers in the files match `raw/summary.md` and `raw/script_stats.md`,
and list everything you could not determine (unreadable text, ambiguous scenes, frames not viewed, odd tool results).
Fix gaps by re-reading the transcript or frames rather than leaving them blank.

## A3. The consolidated report

Write **one report**, `analysis/REPORT.md`, using `templates/report.md`, and send it to the user (also give the
path). Write it in the user's language. It covers all videos of all channels together, and it has these parts:

1. **Executive summary** (half a page): the three or four most important findings and the main recommendation.
2. **What was analysed**: table of channels, videos, durations; what was measured, what was viewed, what could not be
   determined. A channel with one video is "one sample, not a pattern".
3. **One section per competitor channel: how this channel makes its videos.** For each channel, from all its videos:
   - *Script:* typical structure (skeleton in % of runtime), hook type and an example hook line, seconds to topic,
     pacing in words/min, how it keeps people watching (open loops, re-hooks, humour, numbers), tone and signature
     phrases, how it handles evidence, CTA habits, how it ends.
   - *Edit:* cut rate and shot length, shot-type mix, text style (font, size, colour, animation), palette with hex codes,
     characters and imagery, motion language, graphics, branding, measured loudness.
   - *Strengths, weaknesses, and what is unique about this channel.*
   - *Evidence:* video and timestamp references (for example "video 3, 2:10-2:40") for each claim.
4. **Cross-channel comparison**: side-by-side table of the key measures for all channels, what they all do (the
   conventions of the niche), where they differ, and gaps nobody fills.
5. **Recommendations for the user's channel** (the point of the report):
   - **Positioning:** what to copy as convention, what to do differently on purpose, and why that should stand out.
   - **Script blueprint:** section skeleton with target durations and word counts, hook formulas with 2-3 hook directions
     written fresh (not copied), where open loops and re-hooks go, CTA placement, tone and sentence-rhythm rules.
   - **Edit blueprint:** cut rate by section, shot-type mix, text system, palette (hex), motion rules, list of
     components to build, and how hard each is for the user's tools.
   - **Risks and what to avoid** (including competitor elements deliberately **not** copied).
   - **First-video plan:** what to test first and what to measure afterwards.
   Every recommendation cites the competitor pattern behind it. Do not invent view counts or performance; if the user told you which videos
   performed best, weigh them more and say so.
6. **Open questions** for the user.
7. **Appendix:** paths to every per-video `script.md` and `edit.md`, and to the raw measurements and contact sheets.

**Gate A3:** the user reads the report and approves or asks for changes. Fix the report, re-send. After approval,
copy the decisions into `videos/<name>/status.md` and only then continue to phase B (B1 uses the report's script blueprint,
phase C uses its edit blueprint).

---

## Optional: topic and competitor discovery with yt-dlp

Only when the user asks, or has no topic yet. Free, no API key. Ask before installing `yt-dlp`.

- Search: `yt-dlp "ytsearch30:<keywords>" --flat-playlist --dump-json`
- A channel's videos: `yt-dlp "https://www.youtube.com/@<channel>/videos" --flat-playlist --dump-json --playlist-end 60`
- One video's details (date, likes, tags, chapters): `yt-dlp "<url>" --skip-download --dump-json`
- Autocomplete: `https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&q=<keywords>` (append a-z, "how", "why", "vs", the year)

Find outliers (views at least 3 times the channel median) and propose videos for the user to download themselves. If a
number cannot be read, write "not readable": never estimate. Do not download competitor videos on the user's behalf
unless they ask; if they do, save to `competitors/<channel>/`.
