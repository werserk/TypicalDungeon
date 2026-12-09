<!-- Title: imperative subject under 72 characters, no type prefix, no final period; it becomes the squash commit subject.
The body becomes the commit body: replace every [...], delete these comments, keep the trailer block last. -->

## Intent

[What changes for the user or the system, and why, in one or two sentences.]

## Scope

- In: [what this PR changes]
- Out: [what it deliberately leaves alone]
- Spec: [`openspec/changes/<id>/`, or why none: a fix that restores specced behaviour, or a debt file]

## Evidence

| Claim | Command | Output (trimmed) |
|---|---|---|
| [claim] | `[command]` | [real output] |

Not verified: [gaps, or "none"].
New tests: [for each new test, what it protects, which edit fails it, why existing tests miss that edit, red on the base or not; or "none"].

## Risk and rollback

Risk: [low | medium | high], [why]. High means production, data, money or something irreversible: the merge waits for the owner's confirmation.
Rollback: [`git revert` of the squash commit, the steps, or why none is needed].

## Review

Thread: [agent thread id]. Author model: [model]. Reviewer: [a different model], verdict [link, or "pending"].

<!-- Trailer block: the last paragraph, one `Key: value` per line, no blank lines inside.
Spec-Change: the OpenSpec change id, or `none` when the PR has no OpenSpec change.
Tech-Debt: the path of each debt file this PR adds, one line each; omit when none.
Co-Authored-By: one line per model that wrote the change. -->

Spec-Change: [change-id | none]
Tech-Debt: [docs/debt/open/YYYY-MM-DD-slug.md]
Co-Authored-By: [Model name] <noreply@example.com>
