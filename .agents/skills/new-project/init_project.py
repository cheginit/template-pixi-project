"""Replace the template's placeholders in a fresh copy of template-pixi-project.

Run from the new project's root, a git repository with the template's files staged or
committed:

    pixi exec python .agents/skills/new-project/init_project.py \
        --name my-project --title "My Project" \
        --description "Does one thing well." --repo owner/my-project

It rewrites every tracked text file except ``TEMPLATE.md`` and this skill, renames
``src/package_name/`` and its ``package_name.py``, then fails if any placeholder is left.
"""

from __future__ import annotations

import argparse
import keyword
import re
import subprocess
import sys
from pathlib import Path

SKIP = ("TEMPLATE.md", ".agents/skills/new-project/", "pixi.lock")
LEFTOVER = re.compile(r"package[-_]name|PackageName|A short description of the project\.")


def _tracked() -> list[Path]:
    out = subprocess.run(
        ["git", "ls-files", "-z"],  # noqa: S607
        capture_output=True,
        check=True,
    ).stdout
    return [Path(p) for p in out.decode().split("\0") if p and not p.startswith(SKIP)]


def _text(path: Path) -> str | None:
    if path.is_symlink() or not path.is_file():
        return None
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return None


def _checked(args: argparse.Namespace) -> tuple[str, str, str]:
    """Return the module name, docs URL without scheme, and class prefix, or exit."""
    if not re.fullmatch(r"[a-z][a-z0-9]*(-[a-z0-9]+)*", args.name):
        sys.exit(f"--name must be kebab-case: {args.name!r}")
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", args.repo):
        sys.exit(f"--repo must be owner/name: {args.repo!r}")
    module = args.name.replace("-", "_")
    if keyword.iskeyword(module):
        sys.exit(f"--name makes the module {module!r}, a Python keyword")
    # The values land inside double-quoted TOML and Python strings.
    for value in (args.title, args.description):
        if '"' in value or "\\" in value:
            sys.exit(f"use no double quote or backslash in --title or --description: {value!r}")
    owner, repo_name = args.repo.split("/")
    docs = (args.docs_url or f"https://{owner}.github.io/{repo_name}/").removeprefix("https://")
    prefix = args.class_prefix or re.sub(r"\W", "", args.title)
    if not prefix.isidentifier() or not prefix[0].isupper():
        sys.exit(f"--class-prefix must be a CamelCase identifier: {prefix!r}")
    return module, docs, prefix


def main() -> None:
    """Parse the arguments, rewrite the files, rename the package, and check the result."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--name", required=True, help="PyPI name, kebab-case")
    parser.add_argument("--title", required=True, help="display name")
    parser.add_argument("--description", required=True, help="one sentence, ending in a period")
    parser.add_argument("--repo", required=True, help="GitHub owner/name")
    parser.add_argument("--docs-url", help="default: https://<owner>.github.io/<name>/")
    parser.add_argument("--class-prefix", help="prefix of the error class; default: --title")
    args = parser.parse_args()
    module, docs, prefix = _checked(args)

    # Most specific first, so a URL is replaced before the name inside it.
    pairs = [
        ("cheginit.github.io/package-name/", docs.rstrip("/") + "/"),
        ("cheginit.github.io/package-name", docs.rstrip("/")),
        ("cheginit/package-name", args.repo),
        ("A short description of the project.", args.description),
        ("PackageNameError", f"{prefix}Error"),
        ("PackageName", args.title),
        ("package-name", args.name),
        ("package_name", module),
    ]
    changed = 0
    for path in _tracked():
        text = _text(path)
        if text is None:
            continue
        new = text
        for old, value in pairs:
            new = new.replace(old, value)
        if new != text:
            path.write_text(new, encoding="utf-8")
            changed += 1

    src = Path("src") / module
    for old, new in (("src/package_name", src), (src / "package_name.py", src / f"{module}.py")):
        subprocess.run(["git", "mv", str(old), str(new)], check=True)  # noqa: S603, S607

    left = [
        f"{path}:{n}"
        for path in _tracked()
        if (text := _text(path))
        for n, line in enumerate(text.splitlines(), 1)
        if LEFTOVER.search(line)
    ]
    if left:
        sys.exit("placeholders left:\n" + "\n".join(left))
    print(f"rewrote {changed} files; package at {src}")  # noqa: T201


if __name__ == "__main__":
    main()
