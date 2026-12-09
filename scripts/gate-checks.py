#!/usr/bin/env python3
"""Base checks of scripts/gate and of the CI job pr-format. Set up by project-init; stdlib only.

  scripts/gate-checks.py map MAP_FILE          every top-level folder is in the map's code map
  scripts/gate-checks.py debt DIR [--max N]    warn (exit 10) when DIR holds more than N entries
  scripts/gate-checks.py archived              no active OpenSpec change is left at this commit
  scripts/gate-checks.py pr [--event FILE | --title T --body-file F] [--base REF]
                                               PR title, body sections and trailer block

Exit 0 pass, 1 fail, 10 warning. Every problem is one line with the fix.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

WARN = 10
LAST_VERIFIED = re.compile(r"^Last verified: (never\b|\d{4}-\d{2}-\d{2} against [0-9a-f]{7,40}\b)", re.M)
TEMPLATES = (".github/pull_request_template.md", ".github/PULL_REQUEST_TEMPLATE/tech-debt.md")
TRAILER = re.compile(r"^([A-Za-z][A-Za-z0-9-]*): (\S.*)$")
TYPE_PREFIX = re.compile(r"^[\w-]+(\([^)]*\))?!?:\s", re.I)
CHANGE_ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")
AUTHOR = re.compile(r"^.+ <[^<>@\s]+@[^<>\s]+>$")
# First words that look like past, -ing or third-person forms but are imperative.
IMPERATIVE_OK = {
    "bed", "embed", "feed", "need", "seed", "shed", "shred", "speed", "bring", "cling", "fling", "ping", "ring",
    "sing", "sling", "spring", "sting", "string", "swing", "wing", "wring", "alias", "bias", "canvas",
}
NOT_VERBS = {"this", "is", "it", "these", "the", "a", "an"}  # "This adds X", "Is it fixed"


def git(*args, root="."):
    out = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    if out.returncode:
        raise SystemExit(f"git {' '.join(args)}: {out.stderr.strip()}")
    return out.stdout


# --- map ------------------------------------------------------------------------------

def top_folders(root):
    """Top-level folders holding tracked files (staged ones included); dot-folders skipped.
    Untracked folders do not count: build and test artifacts must never trip the map."""
    names = git("ls-files", "-z", "--cached", root=root).split("\0")
    return sorted({n.split("/", 1)[0] for n in names
                   if "/" in n and not n.startswith(".") and (Path(root) / n).exists()})


def code_map_paths(text):
    """Backticked paths in the first column of the table under '## Code map', without a trailing slash."""
    section = re.search(r"^## Code map\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not section:
        return None
    paths = set()
    for line in section.group(1).splitlines():
        cells = line.strip().strip("|").split("|")
        if line.lstrip().startswith("|") and cells:
            paths |= {p.rstrip("/") for p in re.findall(r"`([^`]+)`", cells[0])}
    return paths


def check_map(map_file, root="."):
    path = Path(root) / map_file
    if not path.is_file():
        return [f"{map_file} is missing: the architecture-map skill creates it"]
    text = path.read_text(encoding="utf-8")
    problems = []
    if not LAST_VERIFIED.search(text):
        problems.append(f"{map_file}: add 'Last verified: never' or 'Last verified: <YYYY-MM-DD> against <commit>'")
    listed = code_map_paths(text)
    if listed is None:
        return problems + [f"{map_file}: no '## Code map' section"]
    for folder in top_folders(root):
        if folder not in listed:
            problems.append(f"{map_file}: top-level folder {folder}/ is not in the code map; add a row `{folder}/`")
    return problems


# --- debt and OpenSpec -----------------------------------------------------------------

def debt_entries(folder, root="."):
    path = Path(root) / folder
    return sorted(p.name for p in path.glob("*.md")) if path.is_dir() else []


def active_changes(root="."):
    changes = Path(root) / "openspec" / "changes"
    if not changes.is_dir():
        return []
    return sorted(p.name for p in changes.iterdir() if p.is_dir() and p.name != "archive")


# --- PR title, body, trailers ------------------------------------------------------------

def check_title(title):
    title = title.strip()
    problems = []
    if not title:
        return ["title is empty"]
    if len(title) > 72:
        problems.append(f"title has {len(title)} characters; keep it at 72 or fewer")
    if TYPE_PREFIX.match(title):
        problems.append("title: drop the type prefix (`feat:`, `fix(x):`, `WIP:`); write the imperative subject only")
    if title.endswith("."):
        problems.append("title: drop the final period")
    word = re.sub(r"[^a-z-]", "", title.split()[0].lower())
    if word in NOT_VERBS or word not in IMPERATIVE_OK and (
            (word.endswith("ed") and not word.endswith("eed"))
            or (word.endswith("ing") and len(word) > 4)
            or (word.endswith("s") and not word.endswith(("ss", "us", "is")))):
        problems.append(f"title: start with an imperative verb ('Add', 'Fix'), not '{title.split()[0]}'")
    return problems


def paragraphs(text):
    return [p for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]


def template_shape(text):
    """Section headings, placeholder lines and trailer keys of a PR template."""
    visible = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    headings = re.findall(r"^## (.+?)\s*$", visible, re.M)
    placeholders = {line.strip() for line in visible.splitlines() if re.search(r"\[[^\]]+\]", line)}
    last = paragraphs(visible)[-1].splitlines() if paragraphs(visible) else []
    keys = [m.group(1) for m in map(TRAILER.match, last) if m]
    return headings, placeholders, keys


def changed_files(base, root="."):
    """Files added, modified or deleted between base and HEAD, as {path: status}."""
    out = git("diff", "--name-status", "--no-renames", f"{base}", "HEAD", root=root)
    return {line.split("\t", 1)[1]: line[0] for line in out.splitlines() if "\t" in line}


def check_body(body, root=".", base=None):
    body = body.replace("\r\n", "\n")
    shapes = [(t, template_shape((Path(root) / t).read_text(encoding="utf-8")))
              for t in TEMPLATES if (Path(root) / t).is_file()]
    if not shapes:
        return [f"{TEMPLATES[0]} is missing"]
    present = set(re.findall(r"^## (.+?)\s*$", body, re.M))
    match = next(((t, s) for t, s in shapes if set(s[0]) <= present), None)
    if not match:
        need = " or ".join(", ".join(s[0]) for _, s in shapes)
        return [f"body: use the PR template; it needs the sections {need}"]
    template, (_, placeholders, keys) = match
    problems = []
    if "<!--" in body:
        problems.append("body: delete the template comments; the body becomes the squash commit message")
    for line in body.splitlines():
        if line.strip() in placeholders:
            problems.append(f"body: fill in the template line '{line.strip()}'")
    if not re.search(r"^Risk: (low|medium|high)\b", body, re.M):
        problems.append("body: state 'Risk: low', 'Risk: medium' or 'Risk: high'")
    return problems + check_trailers(body, keys, template, root, base)


def check_trailers(body, keys, template, root, base):
    block = paragraphs(body)[-1].splitlines() if paragraphs(body) else []
    found = [TRAILER.match(line) for line in block]
    if not block or not all(found):
        bad = next((line for line, m in zip(block, found) if not m), "")
        return [f"body: end with the trailer block ({', '.join(keys)}), one 'Key: value' per line;"
                f" not a trailer: '{bad}'"]
    trailers = [(m.group(1), m.group(2).strip()) for m in found]
    problems = [f"trailer {k}: not in {template}; allowed: {', '.join(keys)}" for k, _ in trailers if k not in keys]
    values = {k: [v for key, v in trailers if key == k] for k in keys}
    authors = values.get("Co-Authored-By", [])
    if "Co-Authored-By" in keys and not authors:
        problems.append("trailer Co-Authored-By: add one line per model that wrote the change")
    problems += [f"trailer Co-Authored-By: '{v}' is not 'Name <email>'" for v in authors if not AUTHOR.match(v)]
    changed = changed_files(base, root) if base else None
    if "Spec-Change" in keys:
        problems += check_spec_change(values["Spec-Change"], root, changed)
    if "Tech-Debt" in keys:
        problems += check_tech_debt(values["Tech-Debt"], root, changed)
    return problems


def check_spec_change(values, root, changed):
    if len(values) != 1:
        return ["trailer Spec-Change: give exactly one line, the OpenSpec change id or 'none'"]
    value = values[0]
    if value == "none":
        touched = sorted(p for p in (changed or {}) if p.startswith("openspec/specs/") and p.endswith(".md"))
        return [f"trailer Spec-Change is none but the PR changes {touched[0]}: a spec change needs an OpenSpec change"
                ] if touched else []
    if not CHANGE_ID.match(value):
        return [f"trailer Spec-Change: '{value}' is not a change id (kebab-case) or 'none'"]
    archive = Path(root) / "openspec/changes/archive"
    dated = re.compile(r"\d{4}-\d{2}-\d{2}-" + re.escape(value))
    archived = sorted(p for p in archive.glob("*") if p.is_dir() and dated.fullmatch(p.name))
    if not archived or (Path(root) / "openspec/changes" / value).exists():
        return [f"trailer Spec-Change {value}: archive the change in this PR (openspec archive {value})"]
    prefix = f"openspec/changes/archive/{archived[-1].name}/"
    if changed is not None and not any(p.startswith(prefix) and s == "A" for p, s in changed.items()):
        return [f"trailer Spec-Change {value}: {prefix} was not added by this PR"]
    return []


def check_tech_debt(values, root, changed):
    problems = []
    for value in values:
        if not re.fullmatch(r"docs/debt/open/[^/]+\.md", value) or not (Path(root) / value).is_file():
            problems.append(f"trailer Tech-Debt: '{value}' is not a file in docs/debt/open/")
        elif changed is not None and changed.get(value) != "A":
            problems.append(f"trailer Tech-Debt: {value} was not added by this PR")
    if changed is not None:
        added = sorted(p for p, s in changed.items() if s == "A" and re.fullmatch(r"docs/debt/open/[^/]+\.md", p))
        problems += [f"trailer Tech-Debt: add a line for {p}, added by this PR" for p in added if p not in values]
    return problems


# --- command line -------------------------------------------------------------------------

def report(problems, ok_line=None):
    annotate = os.environ.get("GITHUB_ACTIONS") == "true"
    for p in problems:
        print(f"::error::{p}" if annotate else p)
    if not problems and ok_line:
        print(ok_line)
    return 1 if problems else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("map").add_argument("map_file")
    debt = sub.add_parser("debt")
    debt.add_argument("folder")
    debt.add_argument("--max", type=int, default=10)
    sub.add_parser("archived")
    pr = sub.add_parser("pr")
    pr.add_argument("--event", help="GitHub event JSON ($GITHUB_EVENT_PATH)")
    pr.add_argument("--title")
    pr.add_argument("--body-file")
    pr.add_argument("--base", help="base commit; enables the checks that need the PR diff")
    args = parser.parse_args(argv)

    if args.cmd == "map":
        return report(check_map(args.map_file), f"{args.map_file}: code map covers every top-level folder")
    if args.cmd == "debt":
        entries = debt_entries(args.folder)
        if len(entries) > args.max:
            print(f"{args.folder} holds {len(entries)} entries (more than {args.max}): time for a consolidation pass")
            return WARN
        print(f"{args.folder}: {len(entries)} entries")
        return 0
    if args.cmd == "archived":
        return report([f"openspec/changes/{c}/ is still active: archive it in this PR (openspec archive {c})"
                       for c in active_changes()], "no active OpenSpec change")
    if args.event:
        event = json.loads(Path(args.event).read_text(encoding="utf-8"))["pull_request"]
        title, body = event["title"], event.get("body") or ""
    elif args.title is not None and args.body_file:
        title, body = args.title, Path(args.body_file).read_text(encoding="utf-8")
    else:
        parser.error("pr needs --event, or --title and --body-file")
    return report(check_title(title) + check_body(body, base=args.base), "PR title, body and trailers follow the template")


if __name__ == "__main__":
    sys.exit(main())
