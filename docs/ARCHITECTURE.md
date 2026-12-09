# TypicalDungeon architecture

Last verified: never (skeleton from project-init 0.2.0); set it the first time the map is checked against the code.
Where things live: the table in [`AGENTS.md`](../AGENTS.md#where-things-live). The `architecture-map` skill says how to keep this map true.

## Purpose

A small RPG dungeon game written in Python with pygame. Users: players and the author.

```mermaid
flowchart LR
  user["Person: user"] --> system["System: TypicalDungeon"]
```

## Runtime

Unknown yet: name each process, data store, config file and env variable here when it appears.

## Code map

| Path | Owns |
|---|---|
| `docs/` | This map, decision records, tech-debt entries |
| `openspec/` | Required behaviour (`specs/`) and in-flight changes (`changes/`) |
| `scripts/` | The done gate `scripts/gate` with its checks (`gate-checks.py`) and pinned tool versions (`versions.env`), the merge script and `agent-setup.sh` |

## Key flows

None recorded yet.

## Decisions

None recorded yet. One line per decision, linked to its record.

## Invariants

None recorded yet.
