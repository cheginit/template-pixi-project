# Contributing

Conventions for human contributors and AI coding agents working in this repository. The
docs site renders this file as its contributing guide. Everyone taking part in the
project follows the
[code of conduct](https://github.com/cheginit/package-name/blob/main/CODE_OF_CONDUCT.md).

## Project

<!-- template: replace this section with two or three sentences: what the package does, for whom, and which services or data it touches. Name any skill an agent must read before a risky action, such as one for calls to a live API. -->

`package-name` is a Python library built from the
[template-pixi-project](https://github.com/cheginit/template-pixi-project) template.

## Design record

`docs/design.md` holds every design decision (`D-`), the lessons from past mistakes
(`L-`), and the open questions (`Q-`), each with its rationale and rejected
alternatives. D-01 to D-10 come from the template.

- Before designing a component or proposing an alternative to a rule below, search it.
    Do not reopen an accepted decision without evidence it does not already account for.
- When a change makes or reverses a decision, answers a question, or exposes a mistake
    worth not repeating, update `docs/design.md` in the same change, following the rules
    at its top.

## Design rules

One-line summaries of the decisions any code change can break. The IDs point into
`docs/design.md`.

- `pixi.lock` is committed, and CI tests only the locked versions (D-01).
- Python packages come from PyPI. `[tool.pixi.dependencies]` holds only system libraries
    such as GDAL (D-02).
- `__init__.py` exports through `_LAZY_IMPORTS` and `__getattr__`, and each module in
    `src/` lists its module-level imports in `__lazy_modules__` (D-03).
- A test that reaches a network carries `@pytest.mark.network`, and `pixi r test` never
    runs it (D-08).
- A public name is removed only after a minor release in which it raises a
    `DeprecationWarning` (D-10).

<!-- template: add one line per project decision that a code change can break, citing its D- entry. -->

## Commands

Install [pixi](https://pixi.sh) and run everything through it; each environment is
created on first use. Never call bare `pytest`, `python`, or `pyright`.

| Task                       | Command                             |
| -------------------------- | ----------------------------------- |
| Lint (pre-commit)          | `pixi r lint`                       |
| Dependency audit           | `pixi r audit`                      |
| Type check                 | `pixi r typecheck`                  |
| Test, offline (3.12)       | `pixi r -e test312 test`            |
| Test, offline (3.15)       | `pixi r -e test315 test`            |
| Test, network-marked only  | `pixi r -e test315 test-network`    |
| Test, everything           | `pixi r -e test315 test-all`        |
| Coverage report / HTML     | `pixi r -e test315 report` / `html` |
| Guide examples             | `pixi r -e dev guides`              |
| Run Python                 | `pixi r -e dev python ...`          |
| Spell check (writes fixes) | `pixi r spell`                      |
| Changelog preview          | `pixi r changelog`                  |
| Docs, strict build         | `pixi r docs`                       |
| Docs, live preview         | `pixi r docs-serve`                 |
| Notebooks, sync and run    | `pixi r nb-run`                     |
| Notebooks, pair a new one  | `pixi r nb-pair`                    |
| Update pre-commit hooks    | `pixi r pcupdate`                   |

Environments: `dev`, `test312`, `test315`, `typecheck`, `lint`, `docs`.

A change is done when lint, typecheck, and the offline tests on test312 and test315, the
lowest and highest supported Pythons, pass, plus `pixi r docs` when it touches `docs/`,
`README.md`, `AGENTS.md`, or `zensical.toml`. `.github/workflows/ci.yml` runs the first
three, and `.github/workflows/docs.yml` builds the site on every PR and deploys `main`
to GitHub Pages.

## Code style

- Python >= 3.12, with `from __future__ import annotations` in every file.
- ruff with 100-character lines and `select = ["ALL"]`; pyright in strict mode. Both are
    configured in `pyproject.toml`.
- NumPy-convention docstrings.
- Source in `src/package_name/`, tests in `tests/`.
- A test that reaches a real server carries `@pytest.mark.network`, and CI never
    requires it. pytest's `addopts` deselects the marker, so every pytest call runs
    offline unless it passes `-m network` (`test-network`) or `-m ''` (`test-all`).

## Gotchas

- `addopts` sets `--cov-append` and coverage runs in parallel mode, so coverage
    accumulates across runs. Delete `.coverage` and any `.coverage.*` files before
    trusting a number.
- `report` and `html` depend on `test-all`, so they also run the network-marked tests.
- pyright checks only `src/`, so a green `typecheck` says nothing about `tests/`,
    `scripts/`, or the notebooks.
- `pixi r lint` runs vulture at 80% confidence, which catches only unused imports,
    unused function arguments, and unreachable code. Unused functions, classes, and
    local variables score 60% and pass.
- ruff auto-inserts `from __future__ import annotations`.
- mdformat rewraps markdown to 88 columns during `pixi r lint`. pre-commit's
    `--all-files` sees only git-tracked files, so `pixi r lint` runs
    `scripts/lint_untracked.py` after it to lint untracked, non-ignored files by name.
- `pixi r lint` also runs `scripts/lock_sdists.py`, which fails when `pixi.lock` pins a
    PyPI sdist outside its `ALLOWED` set. A new sdist gets a platform floor in
    `[tool.pixi.workspace] platforms` or an `ALLOWED` entry with its reason.
- The flake8-lazy hook checks only `src/`: it skips `tests/`, `docs/`, `scripts/`, and
    `.agents/`.
- After a change to an environment's Python version, a local environment can keep stale
    packages and miss their entry points (`mkdocs: command not found`). Run
    `pixi reinstall -e <env>`.
- `docs/index.md` only includes `README.md`, and `docs/contributing.md` only includes
    this file. Edit the source files. Links in both must be absolute URLs: a relative
    link resolves against the site, where its target does not exist, and the strict
    build does not catch it.
- Each example in `docs/examples/` is a notebook paired with a jupytext `py:percent`
    script; edit either and commit both, the notebook with its outputs. `pixi r nb-run`
    syncs and executes them in the `dev` environment.
- `pixi r docs` converts each notebook into a Markdown page beside it without running
    it. The generated `.md` files and `*_files/` folders are git-ignored, apart from
    `index.md`. The site also publishes the `.ipynb` and `.py` files, so a link to
    `other.ipynb` downloads the notebook; link `other.md` to reach its page.
- Each notebook gets a card in `docs/examples/index.md` with a thumbnail in
    `docs/examples/images/`, following the existing card. The strict build fails if a
    card links to a notebook that does not exist.
- `pixi r docs` also writes the git-ignored `docs/roadmap.md` from the GitHub milestones
    and issues and `docs/whats-new.md` from the GitHub releases, so a docs build fails
    without network access. The repository comes from `GITHUB_REPOSITORY`, else from the
    `origin` remote. Past the anonymous limit of 60 requests an hour, set
    `GITHUB_TOKEN`.
- `pixi r -e dev guides` runs each `docs/guide/` page's `python` blocks in order as one
    script. A block whose fence follows a `<!-- not run -->` line is shown only.
- `docs/.nav.yml` and `docs/guide/.nav.yml` order the site nav. A page neither file
    lists still appears, at the end of its section, so list a new page where it belongs.
- Skills live in `.agents/skills/`, and `.claude/skills` is a symlink to it for Claude
    Code. The rest of `.agents/` and `.claude/` is git-ignored, for local notes, drafts,
    and review output. `CLAUDE.md` and `CLAUDE.local.md` are git-ignored for personal
    instructions. Claude Code skips this file when either exists in the working
    directory or a parent, so a personal one starts with `@AGENTS.md`.
- A ruleset on `main` names its required checks by job: the
    `Test (<environment>, <runner>)` jobs, the `Install dev (<runner>)` jobs,
    `typecheck`, and `lint` from `ci.yml`, and `build` from `docs.yml`. Renaming a job
    or a matrix entry leaves the old name unreported, so the renaming PR waits forever.
    Swap the name in the ruleset as that PR merges.

<!-- template: add the project's own gotchas: anything that surprised a contributor once and that no check catches. -->

## Git

- Conventional Commits: `<type>[optional scope]: <description>`, with type one of
    `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`.
    A breaking change takes `!` after the type or a `BREAKING CHANGE:` footer.
- Subject under 72 characters, imperative mood.
- git-cliff groups `feat` under Added, `fix` and `revert` under Fixed, and `perf`,
    `refactor`, and `style` under Changed, and leaves the other types out of the release
    notes.
- Every change reaches `main` through a PR from its own branch, named
    `<type>/<short-description>` (`fix/handle-missing-crs`).
- PRs fill in `.github/pull_request_template.md`. A PR names the issue it finishes with
    `Closes #N` in its description.
- git-cliff generates the changelog and release notes from commit messages. Do not edit
    `CHANGELOG.md` by hand.
- `pixi r release v<version> [notes-file]` tags a commit already on `origin/main` and
    pushes that tag, which publishes to PyPI (D-06). Run it only when a maintainer asks.

## Writing style

These rules cover code comments, docstrings, commit messages, PR descriptions, issues,
and docs.

- American spelling. Fix British spellings on sight.
- Active voice, present tense, concise.
- Use an em or en dash only when no comma, colon, semicolon, parentheses, or new
    sentence works.
- Be concrete. A number, name, or mechanism beats an abstraction: "handles errors
    robustly" becomes "retries 429 and 5xx three times, then raises".
- No contrastive framing. Say what a thing is and stop, without a negated counterpart
    added for rhythm or emphasis: "the launch is checked rather than trusted" reads "the
    launch is checked". The ban covers "rather than", "not X but Y", "instead of", and
    "X, not Y" in any position. A real either/or, where both options are live and the
    reader needs to know which was picked, stays.
- Keep terms consistent. Once something has a name, reuse it, because a reader takes a
    new word for a new thing.
- Cut filler ("it's worth noting", "in order to", "when it comes to"), puffery ("plays a
    vital role", "stands as a testament"), and closing summaries that restate what came
    before.
- Banned words: delve, foster, empower, streamline, facilitate, cutting-edge, seamless,
    multifaceted, nuanced, intricate, meticulous, paramount, transformative, elevate,
    embark, supercharge.

Comments and commits:

- Comment only what the code does not say: a decision a reader would not guess, or
    behavior a reader would not see from reading it.
- Keep a comment or commit body to a line or two. Cut the rationale to the sentence that
    stops the next reader from undoing the change.
- Comments describe the code as it stands. History ("used to", "the old code", the bug
    that prompted the change) goes in the commit message.

Reviews and reports:

- A code review follows `REVIEW.md`: what failure looks like here, what to skip, how to
    report, and how deep to go.
- Say which claims you checked against the source and which you infer.
- Reserve prose for what changes the conclusion. Minor issues go in a numbered list at
    the end.
