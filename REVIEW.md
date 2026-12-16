# Reviewing package-name

For every reviewer of a change here, a person or an agent. Read `AGENTS.md` first, and
the `docs/design.md` entries the change touches.

## What failure looks like here

<!-- template: put the project's worst failures first, most severe at the top, each citing its D- or L- entries. Keep the generic items below that still apply. -->

1. **A secret leaks.** A token, key, or credential reaches a log record, an error
    message, a URL, a test fixture, a notebook output, or a commit.
1. **The public surface moves silently.** A public name removed or renamed without the
    deprecation release D-10 asks for.
1. **The import gets heavy.** A heavy package imported at module level outside
    `__lazy_modules__`, or a submodule imported eagerly in `__init__.py`, so
    `import package_name` pays for it (D-03).
1. **A claim outruns its test.** A docstring, docs page, or design-record sentence
    states behavior that no test pins.

## Out of scope

- `pixi.lock`, notebook outputs in `docs/examples/*.ipynb`, and the pages `pixi r docs`
    generates.
- Anything the gate already enforces: ruff with `select = ["ALL"]`, pyright strict on
    `src/`, vulture, flake8-lazy, mdformat, codespell.
- Accepted entries in `docs/design.md`. Challenge one only with evidence or a
    consequence the entry does not account for.

## How to report

- Each finding names the file and line, the input or state that triggers it, and what
    goes wrong. A guess from a name is no finding.
- Mark each finding verified (you read the code or ran a probe) or inferred.
- Tag each one important, nit, or pre-existing (present before this change). Report at
    most three nits.
- Report the class of a bug: when one site has it, list every site that does, so one fix
    round covers them.
- Open with the count, "N findings (I important, P pre-existing)", and say "No findings"
    when there are none.
- Close with what the review did not check: files skipped, tests not run, paths not
    executed.
- On a re-review, give a fixed or still-open verdict on each earlier finding first,
    review only the new diff, and repeat no finding already answered.

## Depth

Match the depth to what a missed bug would cost.

<!-- template: add the modules where a bug costs most to the last row. -->

| Change touches                                                         | Review                                                                                                                     |
| ---------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| Only docs, `pixi.lock`, pre-commit revisions, or tests                 | CI only                                                                                                                    |
| Other code in `src/` or `scripts/`                                     | A review of the diff                                                                                                       |
| The exports in `src/package_name/__init__.py`, or `.github/workflows/` | A review of the whole project at the change, and `/security-review` when the change touches credentials or untrusted input |

After three review rounds on one change, stop and reconsider the approach before a
fourth.
