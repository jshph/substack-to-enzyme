#!/usr/bin/env python3
"""Scrape all posts from a Substack author's publications into markdown files."""

import argparse
import json
import os
import re
import urllib.request
from datetime import datetime
from markdownify import markdownify as md


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())


def slugify(text):
    return re.sub(r"[^\w\-]", "", re.sub(r"\s+", "-", text.lower().strip()))


def discover_publications(username):
    """Discover all publications for a Substack author profile."""
    url = f"https://substack.com/api/v1/user/{username}/public_profile"
    try:
        profile = fetch_json(url)
        pubs = []
        for pub in profile.get("publicationUsers", []):
            p = pub.get("publication", {})
            subdomain = p.get("subdomain")
            name = p.get("name", subdomain)
            if subdomain:
                pubs.append((subdomain, name))
        return pubs
    except Exception:
        return []


def fetch_all_posts(subdomain):
    posts = []
    offset = 0
    while True:
        url = f"https://{subdomain}.substack.com/api/v1/posts?limit=50&offset={offset}"
        batch = fetch_json(url)
        if not batch:
            break
        posts.extend(batch)
        offset += len(batch)
        if len(batch) < 50:
            break
    return posts


def post_to_markdown(post, publication_name):
    title = post.get("title", "Untitled")
    subtitle = post.get("subtitle", "")
    date = post.get("post_date", "")
    slug = post.get("slug", slugify(title))
    canonical_url = post.get("canonical_url", "")
    body_html = post.get("body_html", "")

    body_md = md(body_html, heading_style="ATX", strip=["img"]) if body_html else ""
    body_md = re.sub(r"\n{3,}", "\n\n", body_md.strip())

    date_str = ""
    if date:
        try:
            dt = datetime.fromisoformat(date.replace("Z", "+00:00"))
            date_str = dt.strftime("%Y-%m-%d")
        except Exception:
            date_str = date[:10] if len(date) >= 10 else date

    lines = [
        "---",
        f'title: "{title}"',
    ]
    if subtitle:
        lines.append(f'subtitle: "{subtitle}"')
    lines.append(f"date: {date_str}")
    lines.append(f"publication: {publication_name}")
    if canonical_url:
        lines.append(f"url: {canonical_url}")
    lines.append(f"slug: {slug}")

    podcast_url = post.get("podcast_url")
    if podcast_url:
        lines.append(f"podcast_url: {podcast_url}")
    if post.get("has_voiceover"):
        lines.append("has_voiceover: true")

    lines.append("---")
    lines.append("")
    lines.append(f"# {title}")
    if subtitle:
        lines.append(f"\n*{subtitle}*")
    lines.append("")
    lines.append(body_md)

    return "\n".join(lines), date_str, slug


def main():
    parser = argparse.ArgumentParser(
        description="Scrape a Substack author's posts into markdown files"
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "-u", "--username",
        help="Substack username (from substack.com/@username) — auto-discovers all publications"
    )
    group.add_argument(
        "-s", "--subdomain",
        nargs="+",
        help="Substack subdomain(s) directly (e.g. 'myblog' for myblog.substack.com)"
    )
    parser.add_argument(
        "-o", "--output", default="posts",
        help="Output directory (default: posts/)"
    )
    args = parser.parse_args()

    output_dir = os.path.abspath(args.output)
    os.makedirs(output_dir, exist_ok=True)

    if args.username:
        print(f"Discovering publications for @{args.username}...")
        publications = discover_publications(args.username)
        if not publications:
            print(f"Could not auto-discover. Trying {args.username}.substack.com directly...")
            publications = [(args.username, args.username)]
        else:
            print(f"  Found: {', '.join(name for _, name in publications)}")
    else:
        publications = [(s, s) for s in args.subdomain]

    total = 0
    for subdomain, pub_name in publications:
        print(f"\nFetching posts from {pub_name} ({subdomain}.substack.com)...")
        posts = fetch_all_posts(subdomain)
        print(f"  Found {len(posts)} posts")

        for post in posts:
            content, date_str, slug = post_to_markdown(post, pub_name)
            filename = f"{date_str}-{slug}.md" if date_str else f"{slug}.md"
            filepath = os.path.join(output_dir, filename)

            with open(filepath, "w") as f:
                f.write(content)

            print(f"  Saved: {filename}")
            total += 1

    print(f"\nDone! Scraped {total} posts into {output_dir}/")


if __name__ == "__main__":
    main()
