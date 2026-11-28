"""Transcribe a video or audio file with word-level timestamps (local, free, faster-whisper).

usage: python transcribe.py <audio_or_video> <out.json> [language]

Output: {"duration": s, "language": "en", "words": [{"w": "Right", "start": 0.12, "end": 0.34, "p": 0.98}, ...],
         "segments": [{"text": "...", "start": s, "end": s}, ...]}

The Whisper model (about 1.5 GB) is downloaded once into tools/models/ (or WHISPER_MODEL_DIR).
Set WHISPER_MODEL to use another size, e.g. "small" for a quick draft on a slow machine.
"""
import sys, os, json, time
os.environ.setdefault('HF_HUB_DISABLE_SYMLINKS_WARNING', '1')
from faster_whisper import WhisperModel

MODELS = os.environ.get('WHISPER_MODEL_DIR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models')
MODEL = os.environ.get('WHISPER_MODEL', 'large-v3-turbo')


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    audio, out = sys.argv[1], sys.argv[2]
    lang = sys.argv[3] if len(sys.argv) > 3 else None
    t = time.time()
    model = WhisperModel(MODEL, device='cpu', compute_type='int8',
                         download_root=MODELS, cpu_threads=os.cpu_count())
    segs, info = model.transcribe(audio, language=lang, word_timestamps=True,
                                  vad_filter=False, beam_size=5)
    words, segments = [], []
    for s in segs:
        segments.append(dict(text=s.text.strip(), start=round(s.start, 3), end=round(s.end, 3)))
        for w in s.words:
            words.append(dict(w=w.word.strip(), start=round(w.start, 3), end=round(w.end, 3),
                              p=round(w.probability, 3)))
        print(f'  {s.start:7.2f}s  {s.text.strip()[:80]}', flush=True)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    json.dump(dict(duration=round(info.duration, 3), language=info.language, words=words, segments=segments),
              open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    el = time.time() - t
    print(f'{len(words)} words, audio {info.duration:.1f}s, took {el:.1f}s ({info.duration / el:.1f}x realtime)')


if __name__ == '__main__':
    main()
