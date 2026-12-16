# Design decisions

This page records the design decisions behind `package-name`, the mistakes that shaped
them, and the questions still open. Contributors and coding agents check it before
proposing a design change and update it in the same change that makes or reverses a
decision.

## Maintaining this page

- Search here before deciding. If a decision (`D-`) or lesson (`L-`) covers the case,
    follow it, or argue against it with evidence it does not already account for.
- A new decision gets a `D-` entry with its date. A mistake worth not repeating gets an
    `L-` entry that names the test or CI job catching it, since a comment or a manual
    step fires on nothing.
- Record a decision only when it is hard to reverse: a public name, a wire format, a
    dependency, or a rule other code relies on. A choice that one commit can undo
    without breaking a caller gets no entry.
- To reverse a decision, set the old entry's status to `superseded by D-NN` and keep its
    text. The record of what was tried is the point of this page.
- An answered question (`Q-`) becomes a `D-` entry, and the question's status becomes
    `answered by D-NN`.
- Some decisions have a one-line summary under "Design rules" in `AGENTS.md`. Update
    that line in the same change.
- Never renumber. New entries take the next free number.
- D-01 to D-10 come from the project template. A project that drops one supersedes it
    with its own entry.

Each decision lists its status, date, the decision, why, what was rejected, and its
limits.

## Scope

<!-- template: replace with what the package covers, what it leaves to other packages, and any layering rule new code follows. -->

`package-name` is a Python library. Its scope is not yet recorded.

## Decisions

### D-01: pixi with a committed lock; CI tests the locked versions

- **Status:** accepted.
- **Date:** 2026-10-05.
- **Decision:** pixi manages every environment from `pyproject.toml` and `pixi.lock`,
    and `pixi.lock` is committed. CI installs with `locked: true` and tests only the
    locked versions. A dependency update is its own change, made with `pixi update`.
- **Why:** A test run reproduces on any machine from the lock, and a dependency change
    shows up as a lock diff that a reviewer can read.
- **Rejected:** A scheduled workflow that tested the latest dependencies
    (`test-latest.yml`), removed by the maintainer on 2026-10-05.
- **Limits:** An upstream release that breaks the package shows up only at the next
    `pixi update`.

### D-02: Python packages from PyPI; conda-forge for system libraries only

- **Status:** accepted.
- **Date:** 2026-10-05; the template's geospatial stack became opt-in on 2026-12-16.
- **Decision:** Runtime and development Python packages are PyPI dependencies in
    `[project]` and `[dependency-groups]`. `[tool.pixi.dependencies]` holds only system
    libraries that are hard to build, such as GDAL, PROJ, HDF5, and netCDF, taken from
    conda-forge for development. The template ships no runtime dependencies; a
    geospatial project adds the block in the template's `TEMPLATE.md`.
- **Why:** The package must stay installable with `pip`. conda-forge gives every
    platform the system libraries during development.
- **Rejected:** Taking the Python geospatial packages (geopandas, shapely, pyproj,
    pyogrio) from conda-forge, which a `pip` user would not get.
- **Limits:** A geospatial environment holds two copies of GDAL and GEOS, one inside the
    wheels and one from conda-forge. The duplication is accepted.

### D-03: Lazy loading through `__getattr__` and `__lazy_modules__`

- **Status:** accepted.
- **Date:** 2026-04-12; the ruff setting was dropped on 2026-12-16.
- **Decision:** `__init__.py` exports through `_LAZY_IMPORTS` and a module-level
    `__getattr__`, so a submodule loads on first access, and `TYPE_CHECKING` imports
    keep the names visible to pyright. Each module in `src/` lists its module-level
    imports in `__lazy_modules__`, which does nothing before Python 3.15 and makes them
    natively lazy from 3.15. The flake8-lazy pre-commit hook is the only check on those
    lists. Setting the `EAGER_IMPORT` environment variable to a value other than `0`
    resolves every lazy name at import.
- **Why:** Heavy dependencies such as geopandas or xarray take seconds to import, and
    deferring them keeps `import package_name` fast.
- **Rejected:** ruff's `lint.flake8-tidy-imports.require-lazy` (rule TID254) with
    `include = "all"`. Ruff 0.17 enforces it in every module that declares
    `__lazy_modules__` and flags imports that flake8-lazy keeps eager on purpose:
    modules Python imports at startup (`sys`) and modules used while the module loads
    (`logging` in `_logging.py`, `functools` behind a decorator). Its `exclude` list
    names modules globally, so it cannot follow load-time use per file. Ruff's TID255
    stays on and agrees with flake8-lazy's LZY401.
- **Limits:** Before Python 3.15, a submodule's own imports run when the submodule
    loads.

### D-04: Documentation on Zensical; pages come from their sources

- **Status:** accepted.
- **Date:** 2026-12-16.
- **Decision:** The site builds with Zensical from `zensical.toml`. `pixi r docs` runs a
    strict build, and `.github/workflows/docs.yml` builds every PR and deploys `main` to
    GitHub Pages. `docs/index.md` includes `README.md`, `docs/contributing.md` includes
    `AGENTS.md`, and `docs/license.md` includes `LICENSE`. mkdocstrings builds the API
    page from the docstrings. Notebooks in `docs/examples/` pair with jupytext
    `py:percent` scripts and are committed with their outputs, and
    `scripts/convert_notebooks.py` converts them to Markdown without running them.
    `docs/.nav.yml` orders the nav and ends with a glob, so an unlisted page still
    appears. The build also writes `docs/roadmap.md` and `docs/whats-new.md` from the
    GitHub milestones and releases. Chosen by the maintainer.
- **Why:** Each text has one source, so the site matches the repository. A docs build
    never runs a notebook, so CI never calls the services a notebook uses.
- **Rejected:** MkDocs with mike versioning and mkdocs-jupyter, the template's earlier
    stack.
- **Limits:** Zensical has no versioning yet, so the site shows `main` only. Links in
    included files must be absolute URLs: the strict build passes a relative link whose
    target is missing from the site. A docs build needs network access for the GitHub
    pages.

### D-05: CI pins the pixi version

- **Status:** accepted.
- **Date:** 2026-12-16.
- **Decision:** Every `prefix-dev/setup-pixi` step passes `pixi-version`, now `v0.87.0`,
    and `requires-pixi` in `[tool.pixi.workspace]` sets the same version as the floor
    for local installs. A pixi upgrade edits both, with `pixi.lock`, in its own change.
- **Why:** Without the input, setup-pixi installs the latest pixi on each run, so a pixi
    release changes CI with no commit to show it.
- **Limits:** Dependabot bumps the action's SHA and leaves `pixi-version` alone, so a
    pixi security release needs a manual bump.

### D-06: Releases publish from a `v` tag through trusted publishing

- **Status:** accepted.
- **Date:** 2026-03-18; tag guard and pre-releases added on 2026-12-16.
- **Decision:** `pixi r release v<version> [notes-file]` tags `HEAD` only when it is on
    `origin/main` and pushes that tag alone; the notes file becomes the tag message.
    `.github/workflows/release.yml` accepts PEP 440 final and pre-release tags and stops
    unless the tagged commit is on `main`, so a tag pushed by hand cannot bypass the
    task. It writes a final release's notes with git-cliff and a pre-release's from its
    tag message, builds with uv, checks that each distribution installs, imports, and
    carries the tag's version, and publishes to PyPI through trusted publishing.
- **Why:** No PyPI token lives in the repository, and a tag on an unmerged commit cannot
    publish.
- **Limits:** The PyPI trusted publisher and the `pypi` environment are set up once per
    project, by hand.

### D-07: Tests run on the lowest and highest supported Python

- **Status:** accepted.
- **Date:** 2026-12-16.
- **Decision:** `requires-python = ">=3.12"`. The `test312` and `test315` environments
    run on Linux, macOS, and Windows in CI. `dev`, `typecheck`, and `docs` use 3.15;
    `lint` uses 3.12 so the audit resolves for the floor.
- **Why:** The floor catches code that needs a newer Python, and the ceiling catches
    removals and deprecations in the newest one.
- **Limits:** Python 3.13 and 3.14 run in no CI job. A package with no 3.15 wheel
    installs from its sdist, which `scripts/lock_sdists.py` must allow.

### D-08: Network tests are opt-in

- **Status:** accepted.
- **Date:** 2026-12-16.
- **Decision:** A test that reaches a network carries `@pytest.mark.network`. pytest's
    `addopts` deselects the marker, so `pixi r test` and a bare `pytest` stay offline;
    `test-network` and `test-all` override it. CI runs the network tests in one job,
    after the offline tests pass.
- **Why:** Offline tests stay fast and give the same result on every run, and a service
    outage fails one job.
- **Limits:** A test missing the marker runs offline in CI and fails there when the
    network is down.

### D-09: Agent context lives in the repository

- **Status:** accepted.
- **Date:** 2026-12-16.
- **Decision:** `AGENTS.md` is the contributing guide for people and agents. `REVIEW.md`
    sets the scope and depth of a review. This page records the decisions. Skills live
    in `.agents/skills/`, and `.claude/skills` is a symlink to it. The rest of
    `.agents/` and `.claude/` is git-ignored for local notes and drafts. `CLAUDE.md` and
    `CLAUDE.local.md` are git-ignored for personal instructions, and a personal one
    starts with `@AGENTS.md`: Claude Code reads `AGENTS.md` only when neither exists in
    the working directory or a parent.
- **Why:** Every contributor and agent works from the same rules, versioned with the
    code they describe.
- **Rejected:** A tracked `CLAUDE.md`, which would shadow `AGENTS.md` for Claude Code
    and clash with a contributor's personal one.
- **Limits:** An agent that reads neither `AGENTS.md` nor `.agents/skills/` gets none of
    it. Claude Code finds project skills only under `.claude/skills/`, hence the
    symlink.

### D-10: Deprecate before removing a public name

- **Status:** accepted.
- **Date:** 2026-12-16.
- **Decision:** A public name is removed only after a minor release in which using it
    raises a `DeprecationWarning` that names its replacement.
- **Why:** Callers get one release to migrate, with a warning that tells them how.

## Lessons

<!-- template: L- entries go here, each naming the test or CI job that catches the mistake. -->

None yet.

## Open questions

None yet.
