---
name: new-project
description: >-
  Start a new Python project from template-pixi-project. Copies the template, replaces
  its placeholders with init_project.py, sets the dependency stack, fills every
  `<!-- template: -->` slot in AGENTS.md, REVIEW.md, SECURITY.md, and docs/design.md, records
  the first decisions, adds project skills, and runs the full gate. Use when asked to
  start, scaffold, create, or bootstrap a project, package, or repository from this
  template or with it "as a base".
---

# Start a project from this template

The template's tracked files carry the generic rules: `AGENTS.md` (contributing guide,
commands, gate, writing style), `REVIEW.md`, `docs/design.md` (decisions D-01 to D-10),
and `.agents/skills/`. This skill turns a copy into one project. The copy ends with no
placeholder, no template slot, and no template-only file.

`$T` below is the template checkout (`~/repos/template-pixi-project` on the maintainer's
machine) and `$P` is the new project's directory.

## 1. Gather the inputs

Ask once, in one message, for whatever the request leaves out:

- the PyPI name in kebab-case, which is also the default repository name, and a display
    title;
- a one-sentence description;
- the GitHub `owner/name`, and the docs URL when it is not
    `https://<owner>.github.io/<name>/`;
- what the package does, for whom, and which services, data, or credentials it touches;
- the runtime dependencies, and whether it needs the geospatial stack from
    `TEMPLATE.md`;
- whether to create the GitHub repository, and whether it is public or private.

`curl -s -o /dev/null -w '%{http_code}' https://pypi.org/pypi/<name>/json` prints `404`
when the PyPI name is free.

## 2. Copy the template

Copy the tracked files of the template's checked-out commit, so the project starts its
own history:

```bash
mkdir "$P" && git -C "$T" archive HEAD | tar -x -C "$P"
cd "$P" && git init -q -b main && git add -A
```

`gh repo create <owner>/<name> --template cheginit/template-pixi-project --clone` copies
the template's `main` branch on GitHub instead. It writes to GitHub, so run it only on
the maintainer's yes.

## 3. Replace the placeholders

```bash
pixi exec python .agents/skills/new-project/init_project.py \
  --name <name> --title "<Title>" --description "<One sentence.>" --repo <owner>/<name>
```

The script rewrites every tracked text file except `TEMPLATE.md` and this skill, renames
`src/package_name/` and its `package_name.py`, takes the error class prefix from the
title (`--class-prefix` overrides it), and exits non-zero if a placeholder is left. Then
remove the template-only files:

```bash
git rm -q -r -f TEMPLATE.md .agents/skills/new-project
```

and delete the "Using this template?" quote at the top of `README.md`.

## 4. Set the dependencies

Add the runtime dependencies to `[project] dependencies`, or paste the geospatial block
from the template's `TEMPLATE.md`, following D-02: Python packages come from PyPI, and
`[tool.pixi.dependencies]` holds only system libraries. Then run `pixi lock`. A
dependency with no wheel for Python 3.15 fails `scripts/lock_sdists.py` during
`pixi r lint`; give it an `ALLOWED` entry with its reason or a platform floor.

## 5. Fill the template slots

`git grep -n "<!-- template:"` lists every slot. Replace each comment, and the default
text next to it, as the comment says:

- `AGENTS.md`, Project: what the package does, for whom, the services it touches, and
    any skill an agent reads before a risky action.
- `AGENTS.md`, Design rules: one line per project decision from step 6. Gotchas: delete
    the comment; the list grows as contributors hit surprises.
- `REVIEW.md`: the project's worst failures, most severe first, and the modules where a
    bug costs most in the Depth table.
- `SECURITY.md`: the kinds of report that fit this project.
- `docs/design.md`, Scope: what the package covers and what it leaves to other packages.
    Lessons: delete the comment and keep "None yet."

Write only what the inputs support. A slot the maintainer has not answered keeps its
comment and goes on the report's list of open questions.

## 6. Record the first decisions

Each decision from steps 1 to 5 that is hard to reverse, such as a dependency, a
service, a public name, or a wire format, gets a dated `D-` entry from D-11 on, in the
format of D-01. A template decision the project drops gets a new entry that supersedes
it. Each one a code change can break gets its line under "Design rules" in `AGENTS.md`.

## 7. Add project skills

A skill holds a procedure an agent needs for some tasks only; rules that every task
needs go in `AGENTS.md`. Add one when the project has:

- a live service: credentials, rate limits, which tests and notebooks call it, and what
    evidence to keep (`live-api`);
- fixture or data recording, a release step of its own, or a review checklist for one
    risky module.

A skill is `.agents/skills/<name>/SKILL.md` whose front matter holds `name` and a
one-line `description` of what it does and when to use it. Scripts it runs sit beside
it, and `.claude/skills` already links to the folder. When an agent must read a skill
before an action, the Project section of `AGENTS.md` says so.

## 8. Check and commit

Run the gate from `AGENTS.md`. The first `pixi r lint` rewraps the Markdown lines whose
length the renaming changed, so run it twice and read `git diff` after the first:

```bash
pixi r lint; pixi r lint && pixi r typecheck && pixi r -e test312 test && pixi r -e test315 test
```

`pixi r docs` reads the GitHub milestones and releases of the `origin` repository.
Before that repository exists, run it once with
`GITHUB_REPOSITORY=cheginit/template-pixi-project` to check the build.

This command prints nothing when no trace of the template is left:

```bash
git grep -nE "package[-_]name|PackageName|<!-- template:|A short description of the project" -- ':!pixi.lock'
```

Commit everything as `chore: start from template-pixi-project <sha>`, with the
template's commit from `git -C "$T" rev-parse --short HEAD`.

## 9. Set up GitHub

Each step writes outside the machine, so each needs the maintainer's yes:

- Push to the repository.
- `Settings > Pages > Source`: GitHub Actions.
- PyPI: add a trusted publisher for `release.yml` with the `pypi` environment, and
    create that environment in the repository settings.
- The `CODECOV_TOKEN` secret, when the project reports coverage to Codecov.
- Turn on private vulnerability reporting in the security settings, which `SECURITY.md`
    links.
- A ruleset on `main` requiring the checks that `AGENTS.md` lists under Gotchas.

## 10. Report

List the inputs used, the decisions recorded, every slot left open, the gate results,
and the GitHub steps still to do. A personal `CLAUDE.md` or `CLAUDE.local.md` in the
project must start with `@AGENTS.md`, since Claude Code skips `AGENTS.md` when either
file exists.
