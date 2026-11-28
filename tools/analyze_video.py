"""Measure how a video is edited. Everything is computed locally with ffmpeg/ffprobe + Pillow.

usage: python analyze_video.py <video> <out_dir> [--threshold 0.3] [--width 640] [--sheet-cols 4] [--sheet-rows 3]
                               [--every 6] [--no-audio]

Writes into <out_dir>:
  info.json          resolution, fps, duration, codecs, bitrate
  scenes.json        every cut found: [{"i", "start", "end", "dur"}]
  frames/            scene_<i>_<start>s.jpg (first frame after the cut) + mid_<i>_<t>s.jpg for long scenes
  sheets/            contact sheets, tiles labelled with scene number and time (for Claude to look at)
  palette.json       dominant colours across the key frames
  loudness.json      integrated LUFS, loudness range, true peak, momentary loudness per 5 s, silences
  summary.md         cut rhythm per minute, scene-length stats, loudness summary

Limits (be honest about them in the analysis): scene detection is a threshold on pixel change, so it can miss
cuts between similar shots and can fire on fast motion or flashes; text animating on a static background may count
as cuts. Audio is only MEASURED here, never heard.
"""
import argparse, json, os, re, statistics, subprocess, sys

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit('Pillow is missing: pip install pillow')


def run(cmd, capture_stderr=False):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8', errors='replace')
    return p.stderr if capture_stderr else p.stdout


def probe(video):
    out = run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_format', '-show_streams', video])
    d = json.loads(out)
    v = next((s for s in d['streams'] if s['codec_type'] == 'video'), {})
    a = next((s for s in d['streams'] if s['codec_type'] == 'audio'), {})
    num, _, den = (v.get('avg_frame_rate') or '0/1').partition('/')
    fps = float(num) / float(den or 1) if float(den or 1) else 0
    return dict(duration=float(d['format'].get('duration', 0)), width=v.get('width'), height=v.get('height'),
                fps=round(fps, 3), video_codec=v.get('codec_name'), audio_codec=a.get('codec_name'),
                has_audio=bool(a), bitrate=int(d['format'].get('bit_rate', 0) or 0),
                size_mb=round(int(d['format'].get('size', 0) or 0) / 1e6, 1))


def detect_scenes(video, duration, threshold):
    err = run(['ffmpeg', '-hide_banner', '-nostats', '-i', video, '-an',
               '-vf', f"select='gt(scene,{threshold})',showinfo", '-f', 'null', '-'], capture_stderr=True)
    cuts = sorted({round(float(m), 3) for m in re.findall(r'pts_time:([0-9.]+)', err)})
    cuts = [c for c in cuts if 0.1 < c < duration - 0.1]
    starts = [0.0] + cuts
    scenes = []
    for i, s in enumerate(starts):
        e = starts[i + 1] if i + 1 < len(starts) else duration
        scenes.append(dict(i=i + 1, start=round(s, 2), end=round(e, 2), dur=round(e - s, 2)))
    return scenes


def grab(video, t, path, width):
    run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1',
         '-vf', f'scale={width}:-2', '-q:v', '3', path])
    return os.path.exists(path)


def fmt(t):
    return f'{int(t // 60)}:{t % 60:04.1f}'


def make_frames(video, scenes, out, width, every):
    fdir = os.path.join(out, 'frames')
    os.makedirs(fdir, exist_ok=True)
    items = []  # (scene_i, t, path)
    for s in scenes:
        t0 = min(s['start'] + 0.25, s['end'] - 0.05) if s['dur'] > 0.4 else s['start'] + s['dur'] / 2
        p = os.path.join(fdir, f"scene_{s['i']:03d}_{s['start']:.1f}s.jpg")
        if grab(video, max(t0, 0), p, width):
            items.append((s['i'], t0, p))
        # long scenes: extra frames so text or motion that appears mid-scene is visible
        t = s['start'] + every
        while t < s['end'] - 1.0:
            p = os.path.join(fdir, f"mid_{s['i']:03d}_{t:.1f}s.jpg")
            if grab(video, t, p, width):
                items.append((s['i'], t, p))
            t += every
    items.sort(key=lambda x: x[1])
    return items


def make_sheets(items, out, cols, rows, width):
    sdir = os.path.join(out, 'sheets')
    os.makedirs(sdir, exist_ok=True)
    try:
        font = ImageFont.truetype('arial.ttf', 18)
    except OSError:
        font = ImageFont.load_default()
    per = cols * rows
    paths = []
    for n in range(0, len(items), per):
        chunk = items[n:n + per]
        ims = [Image.open(p).convert('RGB') for _, _, p in chunk]
        tw = width
        th = max(im.height * tw // im.width for im in ims)
        bar = 26
        sheet = Image.new('RGB', (cols * tw, rows * (th + bar)), (20, 20, 20))
        d = ImageDraw.Draw(sheet)
        for k, ((si, t, _), im) in enumerate(zip(chunk, ims)):
            x, y = (k % cols) * tw, (k // cols) * (th + bar)
            sheet.paste(im.resize((tw, im.height * tw // im.width)), (x, y + bar))
            d.text((x + 6, y + 3), f'scene {si}  @ {fmt(t)}', fill=(255, 220, 80), font=font)
        sp = os.path.join(sdir, f'sheet_{n // per + 1:03d}_{fmt(chunk[0][1]).replace(":", "m")}.jpg')
        sheet.save(sp, quality=85)
        paths.append(sp)
    return paths


def palette(items, k=8):
    paths = [p for _, _, p in items][:: max(1, len(items) // 60)]
    counts = {}
    for p in paths:
        im = Image.open(p).convert('RGB').resize((64, 36))
        q = im.quantize(colors=6, method=Image.Quantize.MEDIANCUT)
        pal = q.getpalette()
        for n, c in sorted(q.getcolors(), reverse=True)[:6]:
            rgb = tuple(pal[c * 3:c * 3 + 3])
            key = tuple(v // 24 * 24 + 12 for v in rgb)
            counts[key] = counts.get(key, 0) + n
    total = sum(counts.values()) or 1
    top = sorted(counts.items(), key=lambda x: -x[1])[:k]
    return [dict(hex='#%02x%02x%02x' % c, share=round(n / total, 3)) for c, n in top]


def audio_stats(video, duration):
    err = run(['ffmpeg', '-hide_banner', '-nostats', '-i', video, '-vn', '-af', 'ebur128=peak=true,silencedetect=n=-40dB:d=0.5',
               '-f', 'null', '-'], capture_stderr=True)
    mom = [(float(t), float(m)) for t, m in re.findall(r't:\s*([0-9.]+)\s+TARGET.*?M:\s*(-?[0-9.]+|-inf)', err)
           if m != '-inf']
    buckets = {}
    for t, m in mom:
        buckets.setdefault(int(t // 5) * 5, []).append(m)
    series = [dict(t=k, momentary_lufs=round(statistics.mean(v), 1)) for k, v in sorted(buckets.items())]

    def last(label, unit):
        m = re.findall(label + r':\s*(-?[0-9.]+)\s*' + unit, err)
        return float(m[-1]) if m else None
    sil_s = [float(x) for x in re.findall(r'silence_start: ([0-9.]+)', err)]
    sil_e = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', err)]
    silences = [dict(start=round(a, 2), end=round(b, 2), dur=round(b - a, 2)) for a, b in zip(sil_s, sil_e)]
    return dict(integrated_lufs=last('I', 'LUFS'), loudness_range_lu=last('LRA', 'LU'), true_peak_dbfs=last('Peak', 'dBFS'),
                per_5s=series, silences_ge_0_5s=silences)


def summary(info, scenes, pal, audio, out):
    dur = info['duration']
    lens = [s['dur'] for s in scenes]
    mins = int(dur // 60) + 1
    per_min = [sum(1 for s in scenes if int(s['start'] // 60) == m and s['i'] > 1) for m in range(mins)]
    first30 = sum(1 for s in scenes if 0 < s['start'] < 30)
    L = [f"# Measured edit data\n",
         f"- Duration {fmt(dur)} · {info['width']}x{info['height']} · {info['fps']} fps · {info['video_codec']} / {info['audio_codec']}",
         f"- Scenes detected: **{len(scenes)}** ({len(scenes) / (dur / 60):.1f} cuts per minute)",
         f"- Scene length: mean {statistics.mean(lens):.1f}s · median {statistics.median(lens):.1f}s · min {min(lens):.1f}s · max {max(lens):.1f}s",
         f"- Cuts in first 30 s: {first30} (rate {first30 / 0.5:.1f}/min)",
         "\n## Cuts per minute\n", '| Minute | Cuts |', '|---|---|']
    L += [f'| {m}:00-{m + 1}:00 | {c} |' for m, c in enumerate(per_min)]
    L += ['\n## Scene length distribution\n', '| Bucket | Scenes |', '|---|---|']
    for lo, hi in [(0, 1), (1, 2), (2, 4), (4, 8), (8, 15), (15, 9999)]:
        L.append(f"| {lo}-{hi if hi < 9999 else '+'} s | {sum(1 for x in lens if lo <= x < hi)} |")
    L += ['\n## Dominant colours (key frames)\n', ', '.join(f"{c['hex']} ({c['share'] * 100:.0f}%)" for c in pal)]
    if audio:
        L += ['\n## Audio (measured, NOT heard)\n',
              f"- Integrated {audio['integrated_lufs']} LUFS · loudness range {audio['loudness_range_lu']} LU · true peak {audio['true_peak_dbfs']} dBFS",
              f"- Silences >= 0.5 s at -40 dB: {len(audio['silences_ge_0_5s'])}"
              + (" (few silences usually means a continuous music bed or room tone)" if len(audio['silences_ge_0_5s']) < 3 else '')]
    open(os.path.join(out, 'summary.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video')
    ap.add_argument('out')
    ap.add_argument('--threshold', type=float, default=0.3)
    ap.add_argument('--width', type=int, default=640)
    ap.add_argument('--sheet-cols', type=int, default=4)
    ap.add_argument('--sheet-rows', type=int, default=3)
    ap.add_argument('--every', type=float, default=6.0, help='extra frame every N s inside long scenes')
    ap.add_argument('--no-audio', action='store_true')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    info = probe(a.video)
    json.dump(info, open(os.path.join(a.out, 'info.json'), 'w'), indent=1)
    print('probe ok', info)
    scenes = detect_scenes(a.video, info['duration'], a.threshold)
    json.dump(scenes, open(os.path.join(a.out, 'scenes.json'), 'w'), indent=1)
    print(f'{len(scenes)} scenes')
    items = make_frames(a.video, scenes, a.out, a.width, a.every)
    sheets = make_sheets(items, a.out, a.sheet_cols, a.sheet_rows, a.width // 2 if a.width > 480 else a.width)
    pal = palette(items)
    json.dump(pal, open(os.path.join(a.out, 'palette.json'), 'w'), indent=1)
    audio = None
    if info['has_audio'] and not a.no_audio:
        audio = audio_stats(a.video, info['duration'])
        json.dump(audio, open(os.path.join(a.out, 'loudness.json'), 'w'), indent=1)
    summary(info, scenes, pal, audio, a.out)
    print(f'{len(items)} frames, {len(sheets)} contact sheets -> {a.out}')


if __name__ == '__main__':
    main()
