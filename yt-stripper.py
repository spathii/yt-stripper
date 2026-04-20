#!/usr/bin/env python3
import argparse
import sys
import os
import json
import shutil
import subprocess
import static_ffmpeg
import yt_dlp

static_ffmpeg.add_paths()

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "yt-stripper.json")
FORMATS = ["mp3", "m4a", "flac", "wav", "opus"]


def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE) as f:
            return json.load(f)
    return {}


def print_metadata(filepath):
    ffprobe = shutil.which("ffprobe")
    result = subprocess.run(
        [ffprobe, "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", filepath],
        capture_output=True, encoding="utf-8"
    )
    data = json.loads(result.stdout)
    tags = data["format"].get("tags", {})
    fmt = data["format"]

    streams = data.get("streams", [])
    audio = next((s for s in streams if s.get("codec_type") == "audio"), {})

    duration_s = float(fmt.get("duration", 0))
    minutes, seconds = divmod(int(duration_s), 60)
    bitrate_kbps = int(fmt.get("bit_rate", 0)) // 1000
    sample_rate = int(audio.get("sample_rate", 0))
    has_thumbnail = any(s.get("disposition", {}).get("attached_pic") for s in streams)

    rows = [
        ("Title",       tags.get("title", "—")),
        ("Artist",      tags.get("artist", "—")),
        ("Genre",       tags.get("genre", "—")),
        ("Date",        tags.get("date", "—")),
        ("Duration",    f"{minutes}:{seconds:02d}"),
        ("Bitrate",     f"{bitrate_kbps} kbps (VBR)"),
        ("Sample Rate", f"{sample_rate:,} Hz"),
        ("Art",         "Embedded" if has_thumbnail else "None"),
        ("File",        os.path.basename(filepath)),
    ]

    label_width = max(len(l) for l, _ in rows)
    col_width = max(len(v) for _, v in rows)
    sep = f"+{'-'*(label_width + 2)}+{'-'*(col_width + 2)}+"
    print()
    print(sep)
    for label, value in rows:
        print(f"| {label:<{label_width}} | {value:<{col_width}} |")
    print(sep)
    print()


def build_ydl_opts(fmt, output_dir, embed_thumbnail, verbose, downloaded_files):
    def postprocessor_hook(info):
        if info["status"] == "finished":
            path = info["info_dict"].get("filepath") or info.get("filename")
            if path and path not in downloaded_files:
                downloaded_files.append(path)

    opts = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
        "postprocessors": [
            {"key": "FFmpegMetadata", "add_metadata": True},
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": fmt,
                "preferredquality": "0",  # VBR best — preserves source quality without inflating file size
            },
            *(
                [{"key": "EmbedThumbnail"}]
                if embed_thumbnail and fmt in ("mp3", "m4a")
                else []
            ),
        ],
        "writethumbnail": embed_thumbnail and fmt in ("mp3", "m4a"),
        "quiet": not verbose,
        "no_warnings": not verbose,
        "postprocessor_hooks": [postprocessor_hook],
    }
    return opts


def download(urls, fmt, output_dir, embed_thumbnail, verbose):
    os.makedirs(output_dir, exist_ok=True)
    downloaded_files = []
    opts = build_ydl_opts(fmt, output_dir, embed_thumbnail, verbose, downloaded_files)
    with yt_dlp.YoutubeDL(opts) as ydl:
        errors = ydl.download(urls)
    return errors, downloaded_files


def main():
    config = load_config()
    default_output = config.get("output_dir", ".")

    parser = argparse.ArgumentParser(
        prog="yt-stripper",
        description="Download audio from YouTube videos or playlists.",
    )
    parser.add_argument("urls", nargs="+", metavar="URL", help="YouTube URL(s)")
    parser.add_argument(
        "-f", "--format",
        choices=FORMATS,
        default="mp3",
        help="Output audio format (default: mp3)",
    )
    parser.add_argument(
        "-o", "--output",
        default=default_output,
        metavar="DIR",
        help=f"Output directory (default from config: {default_output})",
    )
    parser.add_argument(
        "--no-thumbnail",
        action="store_false",
        dest="embed_thumbnail",
        help="Skip embedding album art (mp3/m4a only)",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Show yt-dlp output",
    )

    args = parser.parse_args()

    print(f"Format: {args.format} | Output: {os.path.abspath(args.output)}")
    errors, downloaded_files = download(
        args.urls,
        args.format,
        args.output,
        args.embed_thumbnail,
        args.verbose,
    )

    for filepath in downloaded_files:
        if filepath and os.path.exists(filepath):
            print_metadata(filepath)

    sys.exit(errors)


if __name__ == "__main__":
    main()
