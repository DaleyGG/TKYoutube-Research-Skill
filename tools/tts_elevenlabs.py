"""Make a voice with the ElevenLabs API (word timings included).
usage: python tts_elevenlabs.py <voice_text.txt> <out_dir> --voice-id ID [--model M] [--speed 1.1]
                                [--stability 0.5] [--similarity 0.75] [--dry-run] [--redo 2,5]
       python tts_elevenlabs.py --list-voices

The API key is read from ELEVENLABS_API_KEY (environment, or a .env file in the working folder). It is never printed.
The text is split at blank lines into parts of <= 2500 characters; each part is saved as <out_dir>/voice_parts/partNN.mp3
and kept, so a re-run only makes the parts that are missing (or the ones named in --redo). This saves credits.
Output: <out_dir>/voice.mp3 and <out_dir>/voice_tts_words.json, in the same shape as transcribe.py:
        {"duration": s, "source": "elevenlabs", "words": [{"w": "Right", "start": 0.12, "end": 0.34}, ...],
         "segments": [{"text": "...", "start": s, "end": s}, ...]}
--dry-run only counts characters and parts: no API call, no credits.
"""
import argparse, base64, json, os, re, subprocess, sys, time
import requests

API = 'https://api.elevenlabs.io/v1'
MAX_CHARS = 2500
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def api_key():
    """Key from the environment, or from a .env file in the current folder or in the skill folder."""
    key = os.environ.get('ELEVENLABS_API_KEY')
    for env in (os.path.join(os.getcwd(), '.env'), os.path.join(ROOT, '.env')):
        if not key and os.path.exists(env):
            for line in open(env, encoding='utf-8'):
                k, _, v = line.strip().partition('=')
                if k.strip() == 'ELEVENLABS_API_KEY':
                    key = v.strip().strip('"'')
    if not key:
        sys.exit('ELEVENLABS_API_KEY not found: add a line ELEVENLABS_API_KEY=... to a .env file in your working folder.')
    return key


def split_parts(text):
    """Blank-line paragraphs packed into parts of <= MAX_CHARS; a paragraph too long is split at sentence ends."""
    paras = [p.strip() for p in re.split(r'\n\s*\n', text) if p.strip()]
    pieces = []
    for p in paras:
        if len(p) <= MAX_CHARS:
            pieces.append(p)
            continue
        cur = ''
        for s in re.split(r'(?<=[.!?])\s+', p):
            if cur and len(cur) + 1 + len(s) > MAX_CHARS:
                pieces.append(cur)
                cur = s
            else:
                cur = (cur + ' ' + s).strip()
        if cur:
            pieces.append(cur)
    parts, cur = [], ''
    for p in pieces:
        if cur and len(cur) + 2 + len(p) > MAX_CHARS:
            parts.append(cur)
            cur = p
        else:
            cur = (cur + '\n\n' + p).strip()
    if cur:
        parts.append(cur)
    return parts


def duration(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def speak(key, args, text, prev, nxt):
    body = dict(text=text, model_id=args.model, previous_text=prev or None, next_text=nxt or None,
                voice_settings=dict(stability=args.stability, similarity_boost=args.similarity, speed=args.speed))
    for attempt in range(4):
        r = requests.post(f'{API}/text-to-speech/{args.voice_id}/with-timestamps',
                          params=dict(output_format='mp3_44100_128'), headers={'xi-api-key': key}, json=body,
                          timeout=300)
        if r.status_code == 429 and attempt < 3:
            time.sleep(5 * (attempt + 1))
            continue
        if r.status_code != 200:
            sys.exit(f'ElevenLabs error {r.status_code}: {r.text[:500]}')
        return r.json()


def words_from(alignment, offset):
    """Character timings -> word timings (a word = a run of non-space characters)."""
    words, cur, start, end = [], '', None, None
    chars = alignment['characters']
    starts, ends = alignment['character_start_times_seconds'], alignment['character_end_times_seconds']
    for c, s, e in zip(chars, starts, ends):
        if c.isspace():
            if cur:
                words.append(dict(w=cur, start=round(offset + start, 3), end=round(offset + end, 3)))
            cur, start = '', None
        else:
            if start is None:
                start = s
            cur, end = cur + c, e
    if cur:
        words.append(dict(w=cur, start=round(offset + start, 3), end=round(offset + end, 3)))
    return words


def list_voices():
    r = requests.get(f'{API}/voices', headers={'xi-api-key': api_key()}, timeout=60)
    if r.status_code != 200:
        sys.exit(f'ElevenLabs error {r.status_code}: {r.text[:500]}')
    for v in sorted(r.json()['voices'], key=lambda v: v['name']):
        print(f"{v['voice_id']}  {v['name']}  ({v.get('category', '')})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('text', nargs='?')
    ap.add_argument('out_dir', nargs='?')
    ap.add_argument('--voice-id')
    ap.add_argument('--model', default='eleven_multilingual_v2')
    ap.add_argument('--speed', type=float, default=1.0)
    ap.add_argument('--stability', type=float, default=0.5)
    ap.add_argument('--similarity', type=float, default=0.75)
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--redo', default='', help='part numbers to make again, e.g. 2,5')
    ap.add_argument('--list-voices', action='store_true')
    args = ap.parse_args()
    if args.list_voices:
        return list_voices()
    if not (args.text and args.out_dir):
        ap.error('need <voice_text.txt> <out_dir>')

    parts = split_parts(open(args.text, encoding='utf-8').read())
    total = sum(len(p) for p in parts)
    print(f'{len(parts)} parts, {total} characters ({", ".join(str(len(p)) for p in parts)})')
    if args.dry_run:
        return
    if not args.voice_id:
        ap.error('need --voice-id (python tts_elevenlabs.py --list-voices shows them)')

    key = api_key()
    redo = {int(n) for n in args.redo.split(',') if n.strip()}
    pdir = os.path.join(args.out_dir, 'voice_parts')
    os.makedirs(pdir, exist_ok=True)
    for i, text in enumerate(parts, 1):
        mp3, aj = os.path.join(pdir, f'part{i:02d}.mp3'), os.path.join(pdir, f'part{i:02d}.json')
        if os.path.exists(mp3) and os.path.exists(aj) and i not in redo:
            print(f'  part {i:02d}: kept (already made)')
            continue
        res = speak(key, args, text, parts[i - 2][-500:] if i > 1 else '', parts[i][:500] if i < len(parts) else '')
        open(mp3, 'wb').write(base64.b64decode(res['audio_base64']))
        json.dump(dict(text=text, alignment=res['alignment']), open(aj, 'w', encoding='utf-8'), ensure_ascii=False)
        print(f'  part {i:02d}: made, {len(text)} characters')

    words, segments, offset = [], [], 0.0
    with open(os.path.join(pdir, 'list.txt'), 'w', encoding='utf-8') as f:
        for i in range(1, len(parts) + 1):
            mp3 = os.path.join(pdir, f'part{i:02d}.mp3')
            data = json.load(open(os.path.join(pdir, f'part{i:02d}.json'), encoding='utf-8'))
            d = duration(mp3)
            words += words_from(data['alignment'], offset)
            segments.append(dict(text=data['text'], start=round(offset, 3), end=round(offset + d, 3)))
            offset += d
            f.write("file '%s'\n" % os.path.abspath(mp3).replace('\\', '/'))
    out = os.path.join(args.out_dir, 'voice.mp3')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(pdir, 'list.txt'),
                    '-c:a', 'libmp3lame', '-b:a', '192k', out], check=True)   # re-encode: copy gives timestamp gaps at joins
    json.dump(dict(duration=round(offset, 3), source='elevenlabs', voice_id=args.voice_id, model=args.model,
                   words=words, segments=segments),
              open(os.path.join(args.out_dir, 'voice_tts_words.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print(f'{out}: {offset:.1f}s, {len(words)} words')


if __name__ == '__main__':
    main()
