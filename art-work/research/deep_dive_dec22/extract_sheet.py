#!/usr/bin/env python3
"""Download a ~30-min gameplay stretch (or use a local video), extract 20 frames
across the stretch, build a labeled 5x4 contact sheet, and optionally delete temp video."""
import argparse, json, os, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

YTDLP = "/workspace/shared-tools/.venv-ytdlp/bin/yt-dlp"
NODE = "/usr/local/bin/node"
BASE = Path("/workspace/college-hacker-game/art-work/research/deep_dive_dec22")

def run(cmd, check=True):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=check)

def probe_duration(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(path)], check=False)
    try:
        return float(r.stdout.strip())
    except Exception:
        return 0.0

def download_section(url, out_path, start_sec, end_sec):
    s_str = f"{start_sec//3600:02d}:{(start_sec%3600)//60:02d}:{start_sec%60:02d}"
    e_str = f"{end_sec//3600:02d}:{(end_sec%3600)//60:02d}:{end_sec%60:02d}"
    cmd = [
        YTDLP, "--js-runtimes", f"node:{NODE}", "--remote-components", "ejs:github",
        "--no-playlist", "--quiet", "--no-warnings",
        "-f", "worstvideo[height>=240][height<=480]/worst[height>=240]/worst",
        "--download-sections", f"*{s_str}-{e_str}",
        "-o", str(out_path),
        url
    ]
    r = run(cmd, check=False)
    if r.returncode != 0:
        # fallback without --download-sections if short video (<35m)
        cmd2 = [
            YTDLP, "--js-runtimes", f"node:{NODE}", "--remote-components", "ejs:github",
            "--no-playlist", "--quiet", "--no-warnings",
            "-f", "worstvideo[height>=240][height<=480]/worst[height>=240]/worst",
            "-o", str(out_path),
            url
        ]
        r2 = run(cmd2, check=False)
        if r2.returncode != 0:
            raise RuntimeError(f"yt-dlp failed: {r.stderr[:300]} | fallback: {r2.stderr[:300]}")

def extract_frames_and_sheet(video_path, slug, title, source_label, start_offset_sec=0, num_frames=20, max_span_sec=1800):
    dur = probe_duration(video_path)
    if dur <= 1:
        raise RuntimeError(f"Invalid video duration ({dur}) for {video_path}")
    span = min(dur, max_span_sec)
    frames_dir = BASE / "frames" / slug
    frames_dir.mkdir(parents=True, exist_ok=True)

    # Evenly sample num_frames across [2%, 98%] of span
    timestamps = []
    if num_frames == 1:
        timestamps = [span * 0.5]
    else:
        for i in range(num_frames):
            t = span * (0.02 + 0.96 * i / (num_frames - 1))
            timestamps.append(t)

    saved = []
    for idx, t in enumerate(timestamps):
        out_jpg = frames_dir / f"f{idx+1:02d}.jpg"
        cmd = [
            "ffmpeg", "-y", "-ss", f"{t:.2f}", "-i", str(video_path),
            "-frames:v", "1", "-vf", "scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2",
            "-q:v", "4", str(out_jpg)
        ]
        run(cmd, check=False)
        if out_jpg.exists():
            saved.append((out_jpg, start_offset_sec + t))

    if not saved:
        raise RuntimeError(f"No frames extracted from {video_path}")

    cols, rows = 5, 4
    tw, th = 320, 180
    header_h = 36
    sheet = Image.new("RGB", (cols * tw, header_h + rows * th), (18, 20, 24))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
        sfont = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    except Exception:
        font = ImageFont.load_default()
        sfont = font

    mins = span / 60.0
    header_text = f"{title}  |  {mins:.1f} min examined ({len(saved)} frames)  |  {source_label}"
    draw.text((10, 10), header_text[:140], fill=(235, 240, 248), font=font)

    for i, (fp, abs_t) in enumerate(saved[:cols*rows]):
        r_idx, c_idx = divmod(i, cols)
        im = Image.open(fp).convert("RGB")
        x0, y0 = c_idx * tw, header_h + r_idx * th
        sheet.paste(im, (x0, y0))
        mm = int(abs_t // 60)
        ss = int(abs_t % 60)
        label = f"{mm:02d}:{ss:02d}"
        draw.rectangle([x0 + 4, y0 + 4, x0 + 54, y0 + 22], fill=(0, 0, 0))
        draw.text((x0 + 8, y0 + 6), label, fill=(255, 230, 120), font=sfont)

    sheet_path = BASE / "sheets" / f"{slug}_sheet.jpg"
    sheet.save(sheet_path, quality=88)
    return {
        "slug": slug,
        "title": title,
        "source": source_label,
        "minutes_examined": round(mins, 1),
        "frames": len(saved),
        "sheet": str(sheet_path),
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--url", default="")
    ap.add_argument("--local", default="")
    ap.add_argument("--start", type=int, default=120)
    ap.add_argument("--duration", type=int, default=1800)
    ap.add_argument("--keep-video", action="store_true")
    args = ap.parse_args()

    if args.local:
        info = extract_frames_and_sheet(
            Path(args.local), args.slug, args.title, args.url or args.local,
            start_offset_sec=0, num_frames=20, max_span_sec=args.duration
        )
        print(json.dumps(info))
        return

    tmp_tpl = BASE / "tmp_vid" / f"{args.slug}.%(ext)s"
    download_section(args.url, tmp_tpl, args.start, args.start + args.duration)
    matches = list((BASE / "tmp_vid").glob(f"{args.slug}.*"))
    if not matches:
        raise RuntimeError(f"Downloaded file not found for {args.slug}")
    vid = matches[0]
    try:
        info = extract_frames_and_sheet(
            vid, args.slug, args.title, args.url,
            start_offset_sec=args.start, num_frames=20, max_span_sec=args.duration
        )
        print(json.dumps(info))
    finally:
        if not args.keep_video and vid.exists():
            vid.unlink()

if __name__ == "__main__":
    main()
