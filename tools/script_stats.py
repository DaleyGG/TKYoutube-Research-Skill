"""Measure how a script is written, from a transcribe.py JSON (word timestamps).

usage: python script_stats.py <transcript.json> <out.md> [--window 60]

Reports: words per minute (per window), sentence length stats, question and "you" rate, numbers per minute,
longest pauses, most repeated phrases (3-grams) and sentence openers, and a clean timestamped transcript
(one line per sentence) that the analysis can quote from.
"""
import argparse, json, re, statistics
from collections import Counter


def sentences(words):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r'[.!?]["\')\]]*$', w['w']):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def fmt(t):
    return f'{int(t // 60)}:{t % 60:04.1f}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('transcript')
    ap.add_argument('out')
    ap.add_argument('--window', type=float, default=60)
    a = ap.parse_args()
    d = json.load(open(a.transcript, encoding='utf-8'))
    words = d['words']
    if not words:
        raise SystemExit('no words in transcript')
    dur = d['duration']
    sents = sentences(words)
    lens = [len(s) for s in sents]
    text = ' '.join(w['w'] for w in words)
    questions = sum(1 for s in sents if s[-1]['w'].rstrip('"\')').endswith('?'))
    low = re.findall(r"[a-z']+", text.lower())

    L = ['# Script measurements\n',
         f"- Duration {fmt(dur)} · {len(words)} words · **{len(words) / (dur / 60):.0f} words/min overall** · language {d.get('language')}",
         f"- Sentences: {len(sents)} · mean {statistics.mean(lens):.1f} words · median {statistics.median(lens):.0f} · "
         f"shortest {min(lens)} · longest {max(lens)}",
         f"- Questions: {questions} "
         f"· 'you/your' per 100 words: {100 * sum(1 for w in low if w in ('you', 'your', 'youre', 'youll')) / max(1, len(low)):.1f}",
         f"- Numbers spoken: {len(re.findall(r'[0-9][0-9,.%$]*', text))} "
         f"({len(re.findall(r'[0-9][0-9,.%$]*', text)) / (dur / 60):.1f} per minute)"]

    L += ['\n## Words per window\n', f'| Window | Words | Words/min |', '|---|---|---|']
    t = 0.0
    while t < dur:
        n = sum(1 for w in words if t <= w['start'] < t + a.window)
        L.append(f'| {fmt(t)}-{fmt(min(t + a.window, dur))} | {n} | {n / (min(a.window, dur - t) / 60):.0f} |')
        t += a.window

    gaps = sorted(((words[i + 1]['start'] - words[i]['end'], words[i]['end']) for i in range(len(words) - 1)), reverse=True)[:8]
    L += ['\n## Longest pauses\n', '| At | Pause |', '|---|---|'] + [f'| {fmt(at)} | {g:.1f}s |' for g, at in gaps]

    tri = Counter(' '.join(low[i:i + 3]) for i in range(len(low) - 2))
    L += ['\n## Most repeated 3-word phrases (verbal habits)\n'] + [f'- "{p}" x{n}' for p, n in tri.most_common(12) if n > 2]
    op = Counter(' '.join(w['w'].lower().strip(',.') for w in s[:2]) for s in sents)
    L += ['\n## Most common sentence openers\n'] + [f'- "{p}" x{n}' for p, n in op.most_common(10) if n > 2]

    L += ['\n## Timestamped transcript (one line per sentence)\n']
    for s in sents:
        L.append(f"[{fmt(s[0]['start'])}] ({len(s)}w) " + ' '.join(w['w'] for w in s))
    open(a.out, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print(f'wrote {a.out}')


if __name__ == '__main__':
    main()
