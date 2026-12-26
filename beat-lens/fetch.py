#!/usr/bin/env python3
"""Fetch a SoundCloud track's audio as a WAV that analyze.py can read.

Usage:
    python fetch.py <soundcloud-track-url> [out.wav]

Route 1: yt-dlp, if it is installed (simplest, handles most tracks).
Route 2: the public stream route. Reads the track page's hydration data for
the HLS transcoding, discovers the public web client id from SoundCloud's
own JS assets, resolves the stream playlist, and pulls it with ffmpeg.

Output is mono 22050 Hz WAV, the shape the lens expects. Requires ffmpeg
for route 2 (and for most yt-dlp post-processing).
"""
import json
import re
import shutil
import subprocess
import sys


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def curl(url):
    r = run(["curl", "-sL", "-A", "Mozilla/5.0", url], timeout=90)
    return r.stdout


def via_ytdlp(url, out):
    if not shutil.which("yt-dlp"):
        return False
    r = run(["yt-dlp", "-x", "--audio-format", "wav", "-o", out, url], timeout=600)
    return r.returncode == 0


def discover_client_id(page_html):
    assets = re.findall(r'src="(https://a-v2\.sndcdn\.com/assets/[^"]+\.js)"', page_html)
    for asset in assets[:12]:
        js = curl(asset)
        m = re.search(r'client_id["\']?\s*[:=]\s*["\']([A-Za-z0-9]{32})["\']', js)
        if m:
            return m.group(1)
    return None


def via_hls(url, out):
    html = curl(url)
    m = re.search(r"window\.__sc_hydration\s*=\s*(\[.*?\]);", html, re.S)
    if not m:
        return False, "no hydration data on the track page"
    hls = None
    for item in json.loads(m.group(1)):
        if item.get("hydratable") == "sound":
            for tr in item["data"].get("media", {}).get("transcodings", []):
                if tr.get("format", {}).get("protocol") == "hls":
                    hls = tr["url"]
                    break
    if not hls:
        return False, "no HLS transcoding (track may be private or restricted)"
    cid = discover_client_id(html)
    if not cid:
        return False, "could not discover the public web client id"
    resolved = json.loads(curl(f"{hls}?client_id={cid}"))
    r = run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i",
             resolved["url"], "-vn", "-ac", "1", "-ar", "22050", out],
            timeout=900)
    return r.returncode == 0, r.stderr[-300:] if r.returncode else ""


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    url = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else "track.wav"
    if via_ytdlp(url, out):
        print(f"fetched via yt-dlp -> {out}")
        return
    ok, err = via_hls(url, out)
    if ok:
        print(f"fetched via HLS stream -> {out}")
    else:
        print(f"fetch failed: {err}")
        sys.exit(1)


if __name__ == "__main__":
    main()
