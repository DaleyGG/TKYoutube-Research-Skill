# B2: Voice

Offer these options, with a recommendation first and the cost of each. Do what the user picks.

| Option | Who makes it | Cost |
|---|---|---|
| **ElevenLabs (API)** | Claude, with `tools/tts_elevenlabs.py` and the user's own API key | Uses characters from the user's plan |
| **Free TTS (`edge-tts`)** | Claude | Free, lower quality |
| **User supplies the voice** (own recording or made on a website) | The user | n/a |

## Prepare the spoken text (all options)

1. From `script/script.md` create `voice/voice_text.txt`: remove every `[VISUAL: ...]`, headings and `P1.` numbers.
   Keep only the lines to be read, one blank line between paragraphs.
2. Replace hard-to-pronounce names with respellings (for example `Nieuwenhuijs` -> `Nee-ven-hoys`) and list every
   replacement for the user. On-screen text keeps the original spelling.
3. Report the **character count** before anything is generated.

## ElevenLabs

- The API key goes in a `.env` file in the working folder: `ELEVENLABS_API_KEY=...`. Never print it. Make sure `.env` is in `.gitignore`.
- `python SKILL_DIR/tools/tts_elevenlabs.py --list-voices` lists voices (no credits).
- Count first: `python SKILL_DIR/tools/tts_elevenlabs.py voice/voice_text.txt voice --dry-run` (no API call).
- After the user agrees to the character count:
  `python SKILL_DIR/tools/tts_elevenlabs.py voice/voice_text.txt voice --voice-id <ID> --model <model> --speed 1.0 --stability 0.5 --similarity 0.75`
- Output: `voice/voice.mp3`, `voice/voice_tts_words.json` (word timings), and every part kept in `voice/voice_parts/`.
  Re-running only makes missing parts. A part that sounds wrong: `--redo 3` regenerates only part 3.
- Ask the user for the voice, model and settings they want; do not assume.

## Free TTS

`pip install edge-tts`, then for example `edge-tts --voice en-US-AndrewNeural --file voice/voice_text.txt --write-media voice/voice.mp3`.
Free voices are often quiet: normalise the level (see below).

## User supplies the voice

Send `voice/voice_text.txt` (and any voice settings they asked for). They put the file in `voice/`.

## Check before sending (all options)

- Duration, loudness (`ffmpeg ... -af ebur128`), unusually long silences, cut-off ends.
- Transcribe it again (`tools/transcribe.py`) and compare with `voice_text.txt`: missing sentences, wrong names.
  Save as `voice/words.json`; phase C uses it for timing.
- Say clearly: **you have not heard it**; you only measured it and compared the text.

Gate: the user listens and approves. A bad part is regenerated, not the whole voice.
