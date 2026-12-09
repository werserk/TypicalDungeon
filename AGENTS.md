# TypicalDungeon: rules for agents

A small RPG dungeon game written in Python with pygame. Users: players and the author. Lifetime: prototype.

This file holds only what is specific to this repo; general working rules come from each agent's user-level instructions.
Set up by project-init (`.project-init.json` records the catalog version).

## Where things live

A path may not exist yet; when a change first needs it, create it there.

| What | Where |
|---|---|
| Rules for agents | this file |
| Architecture map | `docs/ARCHITECTURE.md`, kept by the `architecture-map` skill |
| Decisions made without a spec | `docs/decisions/`, rule and format in its `README.md` |
| Code locations and callers | codegraph, local index `.codegraph/` (see Codegraph) |
| Done gate | `scripts/gate` |
| Merge | `scripts/merge` |
| PR format and trailers | `.github/pull_request_template.md` |

## Commands

- New clone or worktree: `scripts/agent-setup.sh`.
- Run: `python3 main.py`.
- Fast check while working: `python3 -m compileall -q .`.
- Done: `scripts/gate` is green. CI runs the same command; its result on the head commit is what the merge reads.

## Git

- Repo `werserk/TypicalDungeon` (public); `main` is protected, never commit to it.
- Branch: `<topic>`.
- One change, one PR. Open it as a draft, mark it ready when `scripts/gate` is green locally.
  CI also checks the PR title and body; check them first with `scripts/gate-checks.py pr --title "<title>" --body-file <file>`.
- The PR title and body become the squash commit: write them by the PR template, trailer block last, nothing after it (no generated-by footer).
- Review: a reviewer on a different model than the author checks the PR; the verdict is linked in the PR body.
- Merge only with `scripts/merge` (squash; it refuses unless `gate` is green on the head commit).

No OpenSpec in this repo: no `Spec-Change` trailer and no debt files.
To turn OpenSpec on later (for example when a prototype becomes a product), run project-init in Retrofit mode.

## Codegraph

Find code locations and callers with codegraph before grep. The index is per worktree and not in git:
on first use in a worktree run `codegraph init -y`; after edits, `codegraph sync` keeps it fresh.
Query order: this file, `docs/ARCHITECTURE.md`, codegraph, then the code.

## Boundaries

- This is a test repo for project-init: never change its default branch or settings.
- `.env` stays local (it is ignored); `.env.example` lists the variable names without values.
