# yt-stripper

Downloads audio from YouTube videos and playlists. Saves as MP3 (or other formats), embeds album art and metadata automatically.

## Prerequisites

- **Python 3.9+** — [python.org/downloads](https://www.python.org/downloads/)
- **pip** — included with Python

## Installation

```powershell
pip install yt-dlp static-ffmpeg
```

`static-ffmpeg` bundles ffmpeg and ffprobe — no separate system install needed.

## Configuration

Edit `yt-stripper.json` in the same folder as `main.py` to set your default output directory:

```json
{
  "output_dir": "C:\\temp\\yt-stripper"
}
```

If the file is missing or `output_dir` is not set, files are saved to the current working directory.

## Usage

```
python main.py [options] URL [URL ...]
```

### Options

| Flag | Description |
|------|-------------|
| `-f`, `--format` | Output format: `mp3`, `m4a`, `flac`, `wav`, `opus` (default: `mp3`) |
| `-o`, `--output DIR` | Override output directory |
| `--no-thumbnail` | Skip embedding album art |
| `-v`, `--verbose` | Show detailed yt-dlp download output |

### Examples

```powershell
# Single video (mp3, default output dir)
python main.py "https://www.youtube.com/watch?v=..."

# Full playlist, saved to a specific folder
python main.py -o "D:\Music\Sets" "https://www.youtube.com/playlist?list=..."

# FLAC format with verbose output
python main.py -f flac -v "https://www.youtube.com/watch?v=..."

# Multiple URLs in one shot
python main.py "https://youtube.com/watch?v=..." "https://youtube.com/watch?v=..."
```

## Output

After each download, a metadata summary is printed:

```
+-------------+------------------------------------------+
| Title       | Lane 8 - BBC Radio 1 - Essential Mix     |
| Artist      | This Never Happened                      |
| Genre       | Music                                    |
| Date        | 2018                                     |
| Duration    | 119:13                                   |
| Bitrate     | 261 kbps (VBR)                           |
| Sample Rate | 48,000 Hz                                |
| Art         | Embedded                                 |
| File        | Lane 8 - BBC Radio 1 - Essential Mix.mp3 |
+-------------+------------------------------------------+
```

## Notes

- Audio is encoded at VBR quality 0 (best possible), which preserves the quality ceiling of the YouTube source without inflating file size.
- Album art is embedded automatically for `mp3` and `m4a` formats.
- Playlists are fully supported — pass a playlist URL and all videos will be downloaded.
- yt-dlp should be updated periodically as YouTube changes frequently: `pip install --upgrade yt-dlp`
