# TypicalDungeon: rules for agents

A small RPG dungeon game written in Python with pygame. Users: players and the author. Lifetime: study.

This file holds only what is specific to this repo; general working rules come from each agent's user-level instructions.
Set up by project-init (`.project-init.json` records the catalog version).

## Where things live

A path may not exist yet; when a change first needs it, create it there.

| What | Where |
|---|---|
| Rules for agents | this file |
| Architecture map | `docs/ARCHITECTURE.md`, kept by the `architecture-map` skill |
| Required behaviour | `openspec/specs/` |
| In-flight changes and their decisions | `openspec/changes/<id>/` (`design.md`) |
| Decisions made without a spec | `docs/decisions/`, rule and format in its `README.md` |
| Tech debt | `docs/debt/open/`, format in `docs/debt/README.md` |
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
- Branch: the OpenSpec change id.
- One change, one PR. Open it as a draft, mark it ready when `scripts/gate` is green locally.
  CI also checks the PR title and body; check them first with `scripts/gate-checks.py pr --title "<title>" --body-file <file>`.
- The PR title and body become the squash commit: write them by the PR template, trailer block last.
- Review: a reviewer on a different model than the author checks the PR; the verdict is linked in the PR body.
- Merge only with `scripts/merge` (squash; it refuses unless `gate` is green on the head commit).

Spec boundary: a change that adds or changes a requirement or scenario in `openspec/specs` gets an OpenSpec change, archived in the same PR.
A bug fix that restores what a spec already says is a plain PR. Anything else (a colour, a copy edit, a small tweak, a refactor) adds one file to `docs/debt/open/`.

## Codegraph

Find code locations and callers with codegraph before grep. The index is per worktree and not in git:
on first use in a worktree run `codegraph init -y`; after edits, `codegraph sync` keeps it fresh.
Query order: this file, `docs/ARCHITECTURE.md`, `openspec/specs/`, codegraph, then the code.

## Boundaries

- This is a test repo for project-init: never change its default branch or settings.
- `.env` stays local (it is ignored); `.env.example` lists the variable names without values.
- Never hand-edit OpenSpec's generated `.claude/skills/`, `.claude/commands/opsx/`, `.agents/skills/`: run `openspec update`.
