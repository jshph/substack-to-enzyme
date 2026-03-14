<!-- enzyme:start -->
## Enzyme CLI

Use the Enzyme CLI for retrieving context from this vault. Run all commands from the vault root.

**Vault overview:** `enzyme petri` — see trending entities (tags, links, folders) and their catalysts (thematic phrases that characterize what each entity is about).

**Semantic search:** `enzyme catalyze "query"` — search by concept/theme, not keyword. Example: `enzyme catalyze "creativity and constraints"`.

**Refresh:** `enzyme refresh` — runs automatically before each prompt. Manual use is for CI or hooks only.

**When to use which:**
- `enzyme petri` — "What's in my vault?" / "What have I been thinking about?"
- `enzyme catalyze` — Conceptual queries where you don't have exact text to match
- `grep` — Exact tag, wikilink, or text matches (names, `#tags`, `[[links]]`)

**Tag search:** Tags appear as `- tag` in frontmatter and `#tag` inline. Search without `#` to catch both.

**Reading catalyze results:** Each contributing catalyst includes `presentation_guidance` — profile-specific instructions for how to frame the surfaced content. Follow these when presenting results: they describe how to open, what to notice, and what tone to use.
<!-- enzyme:end -->