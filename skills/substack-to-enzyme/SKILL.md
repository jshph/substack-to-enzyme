---
name: substack-to-enzyme
description: >
  Scrape a Substack author's posts and podcasts into markdown, transcribe audio with Whisper,
  and explore the corpus with Enzyme. Use when someone wants to deeply explore a writer's body of work.
argument-hint: <substack-username-or-subdomain>
user-invocable: true
allowed-tools: Bash, Read, Write, Glob, Grep, AskUserQuestion
---

# Substack to Enzyme

Scrape a Substack author's full body of work — posts, essays, podcast transcripts — into markdown, then index with Enzyme for conceptual exploration.

## Prerequisites

Check and install dependencies as needed:

```bash
# Python + uv (for venv management)
which uv || (echo "Install uv: curl -LsSf https://astral.sh/uv/install.sh | sh")

# Enzyme (for exploration)
which enzyme || (echo "Install Enzyme: curl -fsSL enzyme.garden/install.sh | bash")
```

The plugin ships its own Python scripts (`scrape.py`, `transcribe.py`) and `requirements.txt`. Find them relative to this skill file:

```bash
PLUGIN_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
```

## Arguments

`$ARGUMENTS` is the Substack username (from `substack.com/@username`) or a subdomain (from `subdomain.substack.com`).

## Workflow

### 1. Set up the working directory

Create a directory for this author's content and set up the Python environment:

```bash
# Resolve the plugin root (where scrape.py and transcribe.py live)
PLUGIN_DIR="<resolved path to plugin root>"

# Create working directory
mkdir -p <author-name> && cd <author-name>

# Set up venv
uv venv && uv pip install -r "$PLUGIN_DIR/requirements.txt"
```

### 2. Scrape posts

```bash
# Auto-discover all publications for a username
.venv/bin/python "$PLUGIN_DIR/scrape.py" -u <username>

# Or target specific subdomain(s)
.venv/bin/python "$PLUGIN_DIR/scrape.py" -s <subdomain>
```

This pulls every post via Substack's public API and writes markdown files to `posts/` with YAML frontmatter (title, date, subtitle, publication, podcast metadata).

Report to the user how many posts were scraped and from which publications.

### 3. Check for podcasts

After scraping, check if any posts have podcast audio:

```bash
grep -l "^podcast_url:" posts/*.md
```

If podcasts exist, ask the user if they want to transcribe them. Transcription can be slow — mention the episode count and suggest starting with `-n 3` to test.

```bash
# Transcribe podcast episodes
.venv/bin/python "$PLUGIN_DIR/transcribe.py" <subdomain> -n 3

# Use a better model for higher quality (slower)
.venv/bin/python "$PLUGIN_DIR/transcribe.py" <subdomain> --model medium
```

Whisper model tradeoffs:
- `tiny`/`base`: fast, good enough for exploration
- `small`/`medium`: slower, better for names and technical terms
- `large`: very slow, best quality

### 4. Initialize and index with Enzyme

```bash
enzyme init
enzyme refresh --full
```

Then explore the corpus:

```bash
# See what entities and catalysts have formed
enzyme petri

# Search by concept
enzyme catalyze "what themes keep recurring"
```

### 5. Present findings

After running `enzyme petri` and a few `enzyme catalyze` queries, present what you found. Look for:

- Themes the author keeps circling without naming
- Contradictions between stated positions and actual concerns
- Evolution across time — how their voice or focus shifted
- Connections between posts written years apart
- Gaps or silences that tell their own story (publication pauses, topic changes)

Lead with their words from the excerpts. Open with a question, not a summary.

## Output structure

```
<author>/
├── posts/          # Scraped markdown + transcripts
├── audio/          # Cached podcast audio (for re-runs)
├── .venv/          # Python environment
└── .enzyme/        # Enzyme index
```
