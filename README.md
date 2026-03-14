# substack-to-enzyme

Scrape any Substack author's posts and podcasts into markdown, then explore them with [Enzyme](https://enzyme.garden).

Enzyme turns a folder of markdown into something you can have a conversation with. It finds the themes you keep returning to, the tensions between your ideas, the patterns you haven't noticed — not through keyword search, but by understanding what your writing is *about*.

## Install as a Claude Code skill

```bash
/plugin add jshph/substack-to-enzyme
/plugin install substack-to-enzyme
```

Then invoke with `/substack-to-enzyme <username>` from any Claude Code session. The skill handles setup, scraping, transcription, and Enzyme exploration end-to-end.

## Standalone usage

### Prerequisites

```bash
# uv for Python environment management
curl -LsSf https://astral.sh/uv/install.sh | sh

# Enzyme for exploration
curl -fsSL enzyme.garden/install.sh | bash
```

### Setup

```bash
uv venv && uv pip install -r requirements.txt
```

### 1. Scrape posts

Pull every post from a Substack author into `posts/` as markdown with YAML frontmatter.

```bash
# Auto-discover all publications for a username
.venv/bin/python scrape.py -u username

# Or specify subdomain(s) directly
.venv/bin/python scrape.py -s myblog
.venv/bin/python scrape.py -s myblog otherblog
```

The scraper uses Substack's public API — no auth needed. Each post becomes a markdown file like `2025-05-04-my-post-slug.md` with frontmatter containing title, date, subtitle, publication, and podcast metadata.

#### Finding the right identifier

- **Username**: from `substack.com/@username` — the scraper auto-discovers all their publications
- **Subdomain**: from `myblog.substack.com` — use this if you know the exact publication

### 2. Transcribe podcasts

If any posts have embedded podcast audio (Substack-hosted), transcribe them with Whisper.

```bash
# Transcribe all episodes from a publication
.venv/bin/python transcribe.py myblog

# Limit to first 3 episodes (podcasts can be long)
.venv/bin/python transcribe.py myblog -n 3

# Use a larger model for better accuracy
.venv/bin/python transcribe.py myblog --model medium
```

Whisper model sizes — pick based on your hardware and patience:

| Model | Size | Speed | Quality |
|-------|------|-------|---------|
| `tiny` | 39M | fastest | rough drafts |
| `base` | 74M | fast | good enough for exploration |
| `small` | 244M | moderate | solid |
| `medium` | 769M | slow | high quality |
| `large` | 1550M | very slow | best available |

Transcripts land in `posts/` alongside the written posts, with timestamps:

```markdown
**[0:00]** Hi everyone, this is your host...
**[0:20]** If you've been plugging into the world of DAOs...
```

Audio files are cached in `audio/` so re-runs skip the download.

### 3. Explore with Enzyme

```bash
enzyme init
enzyme refresh --full
```

Then explore:

```bash
# See what entities and catalysts have formed
enzyme petri

# Search by concept, not keyword
enzyme catalyze "tension between technology and human connection"
enzyme catalyze "what keeps coming up across different essays"
```

### What Enzyme finds that search can't

Enzyme doesn't grep for keywords. It generates *catalysts* — questions that probe what's latent in each cluster of content. When you search with `enzyme catalyze`, you're asking those questions, and content surfaces because it *speaks to the question*.

This means you can find things like:
- Themes an author keeps circling without naming
- Contradictions between their stated positions and actual concerns
- The emotional register underneath analytical writing
- Connections between posts written years apart

## Project structure

```
.
├── .claude-plugin/    # Plugin manifest
├── skills/            # Claude Code skill definition
├── scrape.py          # Scrape posts into markdown
├── transcribe.py      # Transcribe podcast audio with Whisper
└── requirements.txt   # Python dependencies
```

Content directories (`posts/`, `audio/`, `.enzyme/`) are created at runtime and gitignored — the repo is just the tools.
