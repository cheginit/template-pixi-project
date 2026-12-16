# Using This Template

> **Delete this file** once you have finished setting up your new project.
>
> To start a project with a coding agent, ask it to use this template as the base. It
> follows `.agents/skills/new-project/SKILL.md`, which runs the steps below and fills in
> the project's agent context. The rest of this file is the manual path.

## 1. Install prerequisites

### pixi

```bash
curl -fsSL https://pixi.sh/install.sh | sh
```

### GitHub CLI (`gh`)

See the [official installation instructions](https://github.com/cli/cli#installation)
for your platform.

### Authenticate with GitHub

```bash
gh auth login
```

Follow the prompts — choose **GitHub.com**, **SSH**, and **Login with a web browser**.
`gh` will generate an SSH key and upload it to your GitHub account automatically if you
don't already have one. Verify the session:

```bash
gh auth status
```

______________________________________________________________________

## 2. Create a new repo from this template

```bash
gh repo create my-new-project \
  --template cheginit/template-pixi-project \
  --private \
  --clone
cd my-new-project
```

## 3. Find & replace all placeholders

`.agents/skills/new-project/init_project.py` makes these substitutions in every tracked
file and renames the package directory:

```bash
uv run --no-project python .agents/skills/new-project/init_project.py \
  --name my-project --title "My Project" --description "Does something great." \
  --repo cheginit/my-project
```

| Placeholder                           | Replace with             | Example                         |
| ------------------------------------- | ------------------------ | ------------------------------- |
| `package-name`                        | PyPI / kebab-case name   | `my-project`                    |
| `package_name`                        | Python / snake_case name | `my_project`                    |
| `PackageName`                         | Display name             | `MyProject`                     |
| `A short description of the project.` | One-line description     | `Does something great.`         |
| `cheginit/package-name`               | `<github-org>/<repo>`    | `cheginit/my-project`           |
| `cheginit.github.io/package-name`     | Docs URL                 | `cheginit.github.io/my-project` |

Files that need updating:

- `pyproject.toml` — `name`, `description`, `urls`, `[tool.coverage.run].source_pkgs`,
    `[tool.ruff.lint.isort].known-first-party`, `[tool.pixi.pypi-dependencies]`
- `zensical.toml` — `site_name`, `site_description`, `site_url`, `repo_url`, `repo_name`
- `src/package_name/` — rename the directory itself to your snake_case name
- `src/package_name/__init__.py` — update the module docstring and imports
- `src/package_name/package_name.py` — rename and replace with your actual code
- `README.md` — fill in the project description and usage
- `CHANGELOG.md` — update the header
- `docs/examples/example.py` — rename and replace with real examples (see step 5)
- `AGENTS.md`, `REVIEW.md`, `SECURITY.md`, `docs/design.md` — fill every
    `<!-- template: -->` slot; `git grep -n "<!-- template:"` lists them

### Agent context

`AGENTS.md` is the contributing guide for people and coding agents, and the docs site
renders it as the Contributing page. `REVIEW.md` sets what a review checks and how deep
it goes. `docs/design.md` records the design decisions; D-01 to D-10 come from this
template, and a project's own decisions continue from D-11. Skills live in
`.agents/skills/`, and `.claude/skills` links to them. Each file marks the places a
project fills in with a `<!-- template: ... -->` comment.

`CLAUDE.md` and `CLAUDE.local.md` stay untracked for personal instructions. Claude Code
skips `AGENTS.md` when either exists, so start a personal one with `@AGENTS.md`.

### Geospatial stack (opt-in)

The template starts with no runtime dependencies. A geospatial project adds this block
to `pyproject.toml`, then runs `pixi lock`:

```toml
[project]
dependencies = [
  "geopandas>=1",
  "numpy>=2",
  "pandas>=2",
  "pyyaml",
  "scipy",
  "shapely>=2",
]

[dependency-groups]
typecheck = [
  "pandas-stubs",
  "pyright",
  "scipy-stubs",
  "types-geopandas",
  "types-pyyaml",
  "types-shapely",
]

[tool.pixi.dependencies]
hdf5 = "*"
libgdal-core = "*"
libnetcdf = "*"
proj = "*"
```

The Python packages stay PyPI wheels, so `pip install` works without conda. pixi takes
the hard system libraries (GDAL, PROJ, HDF5, netCDF) from conda-forge for development.
The environment then holds two copies of GDAL and GEOS, one in the wheels and one from
conda-forge. That duplication is expected.

## 4. Set up the development environment

Install the two environments you need locally:

```bash
# IDE support, running notebooks, and interactive development
pixi install -e dev

# Type checking with pyright
pixi install -e typecheck
```

All other environments (`test312`, `test315`, `lint`, `docs`) are used on-demand or in
CI and do not need to be pre-installed.

### VS Code — Pyright extension

This project uses [Pyright](https://github.com/microsoft/pyright) for type checking.
Install the official VS Code extension for inline diagnostics:

```bash
code --install-extension ms-pyright.pyright
```

Or search for **"Pyright"** in the Extensions panel (`Ctrl+Shift+X` / `Cmd+Shift+X`).
Then point it at the pixi dev environment: open the Command Palette (`Ctrl+Shift+P` /
`Cmd+Shift+P`), run **Python: Select Interpreter**, and pick
`.pixi/envs/dev/bin/python`. The `[tool.pyright]` section in `pyproject.toml` is picked
up automatically.

### Install pre-commit hooks

```bash
pixi r pcupdate  # optionally bump all hooks to latest versions first
pixi r lint      # installs hooks and runs them across the repo
```

### Conventional Commits

This template is set up for [Conventional Commits](https://www.conventionalcommits.org).
All commit messages should follow the `<type>: <description>` format — e.g.
`feat: add raster export`, `fix: handle missing CRS`, `chore: bump dependencies`. See
the Git section of `AGENTS.md` for the types and how they map to release-note sections.

## 5. Manage example notebooks

Notebooks live in `docs/examples/` as **percent-format `.py` files** (the source of
truth) paired with `.ipynb` files. Commit each notebook with its outputs: `pixi r docs`
converts it to a Markdown page beside it without running it.

| Task                      | Command             | When to use                             |
| ------------------------- | ------------------- | --------------------------------------- |
| Sync `.py` → `.ipynb`     | `pixi r nb-sync`    | After editing a `.py` notebook          |
| Execute all notebooks     | `pixi r nb-execute` | Before building docs                    |
| Sync then execute         | `pixi r nb-run`     | Typical pre-commit / pre-docs workflow  |
| Pair an imported `.ipynb` | `pixi r nb-pair`    | One-time setup for an external notebook |

**Adding a new notebook:**

1. Copy `docs/examples/example.py` and rename it.
1. Add a thumbnail at `docs/examples/images/<name>.svg` (or `.png`).
1. Add a card to `docs/examples/index.md` following the existing pattern. The card links
    the generated `<name>.md` page; the strict build fails on a card whose notebook is
    missing.
1. Run `pixi r nb-run` to generate and execute the `.ipynb`.

Guide pages go in `docs/guide/`, listed in `docs/guide/.nav.yml`. `pixi r -e dev guides`
runs each page's `python` blocks in order as one script.

## 6. Common development tasks

```bash
# Run tests (excluding network calls)
pixi r test

# Run all tests including network calls
pixi r test-all

# Type check
pixi r typecheck

# Lint & format (pre-commit on all tracked files, then on untracked ones by name)
pixi r lint

# Build docs (strict); needs network for the roadmap and what's-new pages
pixi r docs

# Serve docs locally
pixi r docs-serve
```

## 7. Lazy loading

Geospatial libraries (`geopandas`, `rasterio`, `xarray`, …) are large and slow to
import. This template is set up so your package's startup time stays fast even when
those libraries are listed as dependencies. See the
[flake8-lazy blog post](https://iscinumpy.dev/post/flake8-lazy/) for the full
background.

### Public API (`__init__.py`)

The `_LAZY_IMPORTS` dict in `__init__.py` wires up `__getattr__` so that submodules and
their exported symbols are only imported the first time they are accessed:

```python
_LAZY_IMPORTS: dict[str, tuple[str, str | None]] = {
    # (attribute name) -> (module to import, attribute inside that module or None)
    "exceptions": ("my_project.exceptions", None),  # whole submodule
    "MyClass": ("my_project.core", "MyClass"),  # single symbol
}
```

The `TYPE_CHECKING` block above it gives pyright full visibility at zero runtime cost.
Add every public symbol here and keep `__all__` in sync.

### Within submodules (`__lazy_modules__`)

Any module that imports a potentially heavy package at module level must declare it in
`__lazy_modules__`. This satisfies the `flake8-lazy` pre-commit hook and is the
forward-compatible preparation for Python 3.15's native `lazy import` syntax:

```python
# src/my_project/raster.py
__lazy_modules__ = ["rasterio", "xarray"]

import rasterio
import xarray as xr
```

On Python < 3.15 the imports are still eager when the submodule is first loaded, but
because the submodule itself is only loaded lazily (via `__getattr__` in `__init__.py`),
the heavy import is deferred until first use. On Python 3.15+ `__lazy_modules__` will
make them natively lazy within the module too.

The `flake8-lazy` hook is the only check on these lists. It flags a module-level import
missing from `__lazy_modules__` (`LZY101`, `LZY102`) and a listed module that the code
touches at import time (`LZY401`). It leaves out modules Python imports at startup
(`sys`) and modules used while the module loads, such as `logging` in `_logging.py` or
`functools` behind a `@functools.cache` decorator.

Ruff's `flake8-tidy-imports.require-lazy` setting (rule `TID254`) stays unset. With
`include = "all"` it asks for every module-level import to be lazy, so it flags the
imports that `flake8-lazy` keeps eager on purpose. Ruff's `TID255` stays on and agrees
with `LZY401`.

### Optional dependencies (`MissingDependencyError`)

For packages that are truly optional, import inside the function and raise
`MissingDependencyError` on failure:

```python
from my_project.exceptions import MissingDependencyError


def read_raster(path: str):
    try:
        import rasterio
    except ImportError as e:
        raise MissingDependencyError("rasterio") from e
    return rasterio.open(path)  # IDE has full type info here
```

`MissingDependencyError` inherits from `ImportError` and produces an actionable install
message. A built-in lookup table handles cases where the import name differs from the
install name (e.g. `cv2` → `opencv`); pass `install_name=` to override.

### Forcing eager imports (CI / debugging)

```bash
EAGER_IMPORT=1 python -c "import my_project"
```

Setting `EAGER_IMPORT` to any value other than `"0"` or empty causes `__init__.py` to
resolve all lazy members immediately, which surfaces `ImportError`s that would otherwise
be hidden until runtime.

## 8. Configure CI/CD secrets

Add these secrets in your GitHub repo settings (`Settings → Secrets → Actions`):

| Secret                     | Purpose                                                                    |
| -------------------------- | -------------------------------------------------------------------------- |
| `CODECOV_TOKEN`            | Coverage uploads to [codecov.io](https://codecov.io)                       |
| `PyPI` (trusted publisher) | PyPI release (configure via PyPI's trusted publisher UI — no token needed) |

## 9. Set up GitHub Pages for docs

`docs.yml` builds the site on every PR and deploys `main` to GitHub Pages. Set the Pages
source once:

`Settings → Pages → Source → GitHub Actions`

`docs/index.md` includes `README.md` and `docs/contributing.md` includes the
contributing guide, so links in those files must be absolute URLs: a relative link
resolves against the site, where its target does not exist, and the strict build does
not catch it.

## 10. Tag a release

First update `CHANGELOG.md` with all commits since the last release:

```bash
pixi r changelog-update
git add CHANGELOG.md && git commit -m "chore: update changelog for v0.1.0"
git push
```

Then tag and publish:

```bash
pixi r release v0.1.0 [notes.md]
```

This tags `HEAD` only when it is already on `origin/main`, then pushes that tag alone.
An optional notes file becomes the tag message, which heads the release notes. A
pre-release tag such as `v0.1.0rc1` gets its tag message as notes and is marked a
pre-release on GitHub.

This triggers the `release.yml` workflow, which:

1. Generates release notes from conventional commits using
    [git-cliff](https://git-cliff.org)
1. Creates a GitHub Release
1. Builds the package and checks that each distribution installs, imports, and carries
    the tag's version
1. Publishes to PyPI
