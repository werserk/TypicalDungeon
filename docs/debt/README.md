# Tech debt

A change outside the spec boundary in `AGENTS.md` (a colour, a copy edit, a small tweak, a refactor) adds one file to `open/`.
One file per entry, so parallel branches never edit the same file.

## Format

`docs/debt/open/YYYY-MM-DD-slug.md`: front matter and one line. No numbers: the path is the id.

```markdown
---
date: 2026-12-09
area: ui
by: claude-opus-5-5
---
Primary button colour changed to brand orange without a spec; the design tokens doc is stale.
```

- `area`: the code map node it touches. `by`: the model or agent that made the change.
- The line says what changed and what it leaves behind.
- No commit field: the squash commit does not exist yet. The PR's `Tech-Debt: docs/debt/open/<file>` trailer links the commit to the entry.

## Consolidation

When `open/` holds more than 10 entries, one change works through them: it updates the docs and code each entry affects and deletes the files.
History stays in git; `Tech-Debt:` trailers of deleted entries point at removed paths by design.
