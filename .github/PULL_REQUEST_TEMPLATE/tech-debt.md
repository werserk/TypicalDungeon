<!-- Short form for a low-risk change with no OpenSpec change that adds one debt file: open it with `?template=tech-debt.md`,
or copy it into `gh pr create --body-file`. Anything riskier uses the full template. Title rules and trailers as there. -->

## Change

[One sentence: what changed and why it needs no spec.]

## Evidence

`[command]`: [real output, trimmed].

Risk: low. Rollback: `git revert` of the squash commit.

Spec-Change: none
Tech-Debt: [docs/debt/open/YYYY-MM-DD-slug.md]
Co-Authored-By: [Model name] <noreply@example.com>
