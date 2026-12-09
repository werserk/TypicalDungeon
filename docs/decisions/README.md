# Decisions

A decision inside an OpenSpec change lives in that change's `design.md` and is archived with it.
A decision made without a spec gets a file here only when it touches more than one module or reverses an earlier decision.
A smaller non-obvious choice keeps its why in a code comment where it applies.

## Format

One file per decision, `docs/decisions/YYYY-MM-DD-slug.md`. No numbers: the path is the id.

```markdown
---
date: 2026-12-09
status: accepted
supersedes: docs/decisions/2026-10-02-cache-in-dict.md
---
# Cache in SQLite

Context: one process needs a cache that survives restarts.
Decision: SQLite file next to the app data.
Rejected: Redis, operations cost for one process; an in-memory dict, lost on restart.
Revisit when: a second writer appears.
```

- `status` is `accepted` or `superseded`; omit `supersedes` when the record replaces nothing.
- To replace a decision, name the old path in `supersedes` and set the old file's `status: superseded` in the same PR.
- Add one line for the record under Decisions in `docs/ARCHITECTURE.md`.
