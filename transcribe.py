#!/usr/bin/env python3
"""Download and transcribe Substack podcast episodes using Whisper."""

import argparse
import json
import os
import urllib.request
import whisper

WHISPER_MODEL = "base"  # options: tiny, base, small, medium, large


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())


def download_audio(url, dest):
    if os.path.exists(dest):
        print(f"    Audio already downloaded: {os.path.basename(dest)}")
        return
    print(f"    Downloading audio...")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as resp:
        with open(dest, "wb") as f:
            while True:
                chunk = resp.read(8192)
                if not chunk:
                    break
                f.write(chunk)
    size_mb = os.path.getsize(dest) / (1024 * 1024)
    print(f"    Downloaded: {size_mb:.1f} MB")


def format_timestamp(seconds):
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    if h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


def transcribe_audio(audio_path, model):
    print(f"    Transcribing (this may take a while)...")
    return model.transcribe(audio_path, verbose=False)


def segments_to_markdown(result, title, date, slug, pub_name, podcast_url, duration_secs):
    duration_str = format_timestamp(duration_secs) if duration_secs else "unknown"

    lines = [
        "---",
        f'title: "{title} (Transcript)"',
        f"date: {date}",
        f"publication: {pub_name}",
        f"slug: {slug}-transcript",
        f"source_audio: {podcast_url}",
        f"duration: {duration_str}",
        "type: transcript",
        "---",
        "",
        f"# {title} — Transcript",
        "",
    ]

    for seg in result["segments"]:
        ts = format_timestamp(seg["start"])
        text = seg["text"].strip()
        lines.append(f"**[{ts}]** {text}")
        lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Transcribe Substack podcast episodes")
    parser.add_argument(
        "subdomain", nargs="+",
        help="Substack subdomain(s) to transcribe (e.g. 'myblog' for myblog.substack.com)"
    )
    parser.add_argument("-n", "--limit", type=int, default=None, help="Max episodes to transcribe")
    parser.add_argument("--model", default=WHISPER_MODEL, help="Whisper model size (tiny/base/small/medium/large)")
    parser.add_argument("-o", "--output", default="posts", help="Output directory for transcripts (default: posts/)")
    parser.add_argument("--audio-dir", default="audio", help="Directory to cache downloaded audio (default: audio/)")
    args = parser.parse_args()

    output_dir = os.path.abspath(args.output)
    audio_dir = os.path.abspath(args.audio_dir)
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(audio_dir, exist_ok=True)

    print(f"Loading Whisper model '{args.model}'...")
    model = whisper.load_model(args.model)
    print(f"Model loaded.\n")

    done = 0
    for subdomain in args.subdomain:
        print(f"Fetching posts from {subdomain}.substack.com...")
        posts = fetch_json(f"https://{subdomain}.substack.com/api/v1/posts?limit=50")

        podcast_posts = [p for p in posts if p.get("podcast_url")]
        print(f"Found {len(podcast_posts)} episodes with audio.\n")

        for i, post in enumerate(podcast_posts, 1):
            title = post["title"]
            slug = post["slug"]
            date = post.get("post_date", "")[:10]
            podcast_url = post["podcast_url"]
            duration = post.get("podcast_duration", 0)
            pub_name = subdomain

            transcript_filename = f"{date}-{slug}-transcript.md"
            transcript_path = os.path.join(output_dir, transcript_filename)

            if os.path.exists(transcript_path):
                print(f"[{i}/{len(podcast_posts)}] {title} — already transcribed, skipping")
                continue

            print(f"[{i}/{len(podcast_posts)}] {title} ({format_timestamp(duration)})")

            audio_filename = f"{date}-{slug}.mp3"
            audio_path = os.path.join(audio_dir, audio_filename)
            download_audio(podcast_url, audio_path)

            result = transcribe_audio(audio_path, model)

            md = segments_to_markdown(result, title, date, slug, pub_name, podcast_url, duration)
            with open(transcript_path, "w") as f:
                f.write(md)
            print(f"    Saved: {transcript_filename}")
            print()

            done += 1
            if args.limit and done >= args.limit:
                print(f"Reached limit of {args.limit} transcriptions.")
                break

        if args.limit and done >= args.limit:
            break

    print("Done!")


if __name__ == "__main__":
    main()
