# video-research

A skill for Claude Code that makes a YouTube video from start to finish, **starting from the competitor videos you
collect**. You drop their videos into a folder; Claude transcribes and measures every one, then writes a scene-by-scene
breakdown of how its **script** is built and how it is **edited**. Then it sends you **one report** covering all channels: how
each one makes its videos, how they compare, and what to do on your own channel. After that it writes the script,
makes the voice, plans and renders the video, and writes the title, description and tags. It stops for your approval after every step.

It is not tied to any channel, style or editor.

```
A. Research        Intake -> analyse every video of every channel -> ONE consolidated report
B. Pre-production  Script (outline, then full) -> Voice
C. Production      Edit plan -> storyboard -> segments -> full render
D. Publish         Title, description, tags -> thumbnail ideas
```

## Install

1. Put this folder where Claude Code finds skills, for example `~/.claude/skills/video-research/`
   (or `<your project>/.claude/skills/video-research/`).
2. Requirements for the research tools:
   - Python 3.10+ and `pip install -r requirements.txt` (faster-whisper, Pillow, requests)
   - ffmpeg and ffprobe on your PATH (Windows: `winget install Gyan.FFmpeg`)
   - The first transcription downloads a Whisper model (about 1.5 GB) once into `tools/models/`.
3. Optional: `edge-tts` (free voices), an ElevenLabs API key (paid voices), `yt-dlp` (topic discovery).
4. Phase C needs a way to make the video. Tell Claude which you use. For code rendering you install a Remotion skill
   yourself; this repo does not bundle one. Claude tells you if something is missing.

## Use

In your working folder:

```
competitors/
  Some Channel/
    how-they-explained-x.mp4
    another-video.mp4
  Other Channel/
    their-best-video.mp4
```

Then ask Claude: *"Use the video-research skill. Analyse the videos in competitors/ for a new video about <topic>."*
It reads `SKILL.md`, then `steps/A-research.md`, and asks before each step.

Keep your working folders out of git. Add this to your `.gitignore`:

```
competitors/
analysis/
videos/
.env
tools/models/
```

Competitor videos and the quotes in the analyses belong to their creators. The skill never uploads them; keep them on your machine.

## What phase A produces

Claude analyses everything without stopping. For each video it writes `analysis/<channel>/<video>/script.md` (hook word for word, beat-by-beat table, open-loops ledger, rhythm,
claims, emotion curve, CTAs, skeleton) and `edit.md` (cut rhythm, a row for every scene with on-screen text and motion,
visual system, motion language, measured loudness, recreation notes), plus the raw measurements and contact sheets.
These are working notes. What you receive is `analysis/REPORT.md`: one section per competitor channel, a cross-channel
comparison, and recommendations for your channel (positioning, script blueprint, edit blueprint, first-video plan).

## Limits

- Claude cannot hear audio. Loudness and silences are measured; music and sound effects are inferred and flagged as such.
- Cut detection is a pixel-change threshold: animated text or screen recordings can inflate it and soft dissolves can hide
  cuts. The analysis says which threshold was used.
- One competitor video is a sample, not a pattern.

## Layout

```
SKILL.md        entry point and rules
steps/          A-research, B1-script, B2-voice, C-production, D-publish
templates/      per-video analysis, report, status
tools/          transcribe.py, script_stats.py, analyze_video.py, tts_elevenlabs.py
```
