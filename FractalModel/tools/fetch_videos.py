#!/usr/bin/env python3
"""Fetch transcripts (and optional frame contact sheets) for the 75 TTrades videos, in watch order.

Run this on your own computer: YouTube blocks cloud servers, not normal home connections.

    pip install yt-dlp                                  # once
    python FractalModel/tools/fetch_videos.py           # all 75 transcripts
    python FractalModel/tools/fetch_videos.py --only 1-12 --frames   # first 12, with frame sheets

Frames need ffmpeg on your PATH (https://ffmpeg.org/download.html). If YouTube asks you to sign in,
add --browser chrome (or firefox, edge, safari) so yt-dlp uses that browser's YouTube cookies.

Output (next to videos.tsv):
    transcripts/NN_<video id>.md     timestamped transcript, one paragraph per ~30 seconds
    frames/NN_<video id>/sheet_*.jpg 3x3 contact sheets, one frame every --every seconds
Commit and push the transcripts folder (and the frame sheets if you like) so they can be reviewed.
"""
import argparse, csv, html, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent / 'videos'


def parse_range(spec, total):
    keep = set()
    for part in spec.split(','):
        part = part.strip()
        if '-' in part:
            a, b = part.split('-', 1)
            keep.update(range(int(a), int(b) + 1))
        elif part:
            keep.add(int(part))
    return {n for n in keep if 1 <= n <= total}


def vtt_to_text(vtt_path, block=30):
    """YouTube auto-captions repeat each line as it scrolls; keep each new line once, grouped by time."""
    cues, start, seen_last = [], None, ''
    ts = re.compile(r'(\d+):(\d+):(\d+)\.\d+\s+-->')
    for raw in vtt_path.read_text(encoding='utf-8', errors='ignore').splitlines():
        m = ts.match(raw)
        if m:
            start = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3))
            continue
        line = html.unescape(re.sub(r'<[^>]+>', '', raw)).strip()
        if not line or start is None or line in ('WEBVTT',) or line.startswith(('Kind:', 'Language:')):
            continue
        if line == seen_last:
            continue
        seen_last = line
        cues.append((start, line))
    out, cur_t, cur = [], None, []
    for t, line in cues:
        if cur_t is None or t - cur_t >= block:
            if cur:
                out.append((cur_t, ' '.join(cur)))
            cur_t, cur = t, []
        if not cur or cur[-1] != line:
            cur.append(line)
    if cur:
        out.append((cur_t, ' '.join(cur)))
    return out


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--only', help='watch-order numbers, e.g. 1-12 or 3,7,20-25')
    ap.add_argument('--frames', action='store_true', help='also make frame contact sheets (needs ffmpeg)')
    ap.add_argument('--every', type=int, default=20, help='seconds between frames (default 20)')
    ap.add_argument('--browser', help='use this browser\'s cookies if YouTube asks you to sign in')
    ap.add_argument('--force', action='store_true', help='fetch again even if the transcript exists')
    a = ap.parse_args()

    if not shutil.which('yt-dlp'):
        sys.exit('yt-dlp not found. Install it with:  pip install yt-dlp')
    if a.frames and not shutil.which('ffmpeg'):
        sys.exit('--frames needs ffmpeg on your PATH: https://ffmpeg.org/download.html')

    rows = list(csv.DictReader((HERE / 'videos.tsv').open(encoding='utf-8'), delimiter='\t'))
    pick = parse_range(a.only, len(rows)) if a.only else set(range(1, len(rows) + 1))
    (HERE / 'transcripts').mkdir(exist_ok=True)
    cookies = ['--cookies-from-browser', a.browser] if a.browser else []
    failed = []

    for r in rows:
        n, vid = int(r['n']), r['youtube_id']
        if n not in pick:
            continue
        url = f'https://www.youtube.com/watch?v={vid}'
        name = f'{n:02d}_{vid}'
        out_md = HERE / 'transcripts' / f'{name}.md'
        print(f'[{n:02d}/75] {r["title"]}')
        with tempfile.TemporaryDirectory() as tmp:
            if a.force or not out_md.exists():
                res = run(['yt-dlp', *cookies, '--skip-download', '--write-subs', '--write-auto-subs',
                           '--sub-langs', 'en.*,en', '--sub-format', 'vtt', '-o', f'{tmp}/%(id)s.%(ext)s', url])
                vtts = sorted(Path(tmp).glob('*.vtt'), key=lambda p: ('orig' in p.name, len(p.name)))
                if not vtts:
                    failed.append((n, vid, res.stderr.strip().splitlines()[-1:] or ['no captions']))
                    print('    no transcript:', failed[-1][2][0])
                else:
                    paras = vtt_to_text(vtts[0])
                    lines = [f'# {n:02d} · {r["title"]}', '',
                             f'- Video: https://youtu.be/{vid}', f'- Written lesson: {r["lesson_url"]}',
                             f'- Part: {r["part"]} · Teaches: {r["teaches"]}', '']
                    lines += [f'**[{t // 60:02d}:{t % 60:02d}]** {p}\n' for t, p in paras]
                    out_md.write_text('\n'.join(lines), encoding='utf-8')
                    print(f'    transcript: {len(paras)} paragraphs')
            if a.frames:
                fdir = HERE / 'frames' / name
                if fdir.exists() and not a.force:
                    continue
                res = run(['yt-dlp', *cookies, '-f', 'bv*[height<=480]/b[height<=480]/worst', '-o', f'{tmp}/v.%(ext)s', url])
                vids = list(Path(tmp).glob('v.*'))
                if not vids:
                    print('    no video for frames')
                    continue
                fdir.mkdir(parents=True, exist_ok=True)
                run(['ffmpeg', '-loglevel', 'error', '-i', str(vids[0]), '-vf',
                     f'fps=1/{a.every},scale=640:-1,tile=3x3', str(fdir / 'sheet_%02d.jpg')])
                print(f'    frames: {len(list(fdir.glob("*.jpg")))} sheets')

    if failed:
        print('\nNo transcript for:', ', '.join(f'#{n}' for n, _, _ in failed))
        print('Try again with --browser <your browser> if YouTube asked to sign in.')


if __name__ == '__main__':
    main()
