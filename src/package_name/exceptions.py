"""Exceptions for package_name."""

from __future__ import annotations

__all__ = ["MissingDependencyError", "PackageNameError"]

# Map import name → conda-forge / pip install name when they differ.
_INSTALL_NAMES: dict[str, str] = {
    "cv2": "opencv",
    "PIL": "pillow",
    "skimage": "scikit-image",
    "sklearn": "scikit-learn",
}


class PackageNameError(Exception):
    """Base exception for all package_name errors."""

    def __init__(self) -> None:
        self.message = "name must not be empty."
        super().__init__(self.message)


class MissingDependencyError(ImportError):
    """Raised when an optional dependency is not installed.

    Use this inside functions that require optional heavy packages so that
    the error is only raised on first use, not at import time.

    Parameters
    ----------
    package : str
        The importable module name (e.g. ``"rasterio"``).
    install_name : str, optional
        Override the install name when it differs from the import name
        (e.g. ``"opencv"`` for ``"cv2"``).  Falls back to a built-in
        lookup table, then to ``package`` itself.

    Examples
    --------
    >>> def read_raster(path):
    ...     try:
    ...         import rasterio
    ...     except ImportError as e:
    ...         raise MissingDependencyError("rasterio") from e
    ...     return rasterio.open(path)
    """

    def __init__(self, package: str, *, install_name: str | None = None) -> None:
        pkg = install_name or _INSTALL_NAMES.get(package, package)
        super().__init__(
            f"Optional dependency '{package}' is not installed.\n"
            f"Install it with:  pip install {pkg}\n"
            f"             or:  conda install -c conda-forge {pkg}"
        )
