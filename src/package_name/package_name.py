"""Core module for package_name."""

from __future__ import annotations

__lazy_modules__ = ["package_name.exceptions"]

from package_name.exceptions import PackageNameError

__all__ = ["hello"]


def hello(name: str = "world") -> str:
    """Return a greeting string.

    Parameters
    ----------
    name : str, optional
        The name to greet, by default "world".

    Returns
    -------
    str
        A greeting string.

    Raises
    ------
    PackageNameError
        If ``name`` is an empty string.

    Examples
    --------
    >>> hello()
    'Hello, world!'
    >>> hello("Alice")
    'Hello, Alice!'
    """
    if not name:
        raise PackageNameError
    return f"Hello, {name}!"
