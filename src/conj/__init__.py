"""Conjugo: verb conjugation in the terminal for French, Italian, Spanish, Portuguese, English,
German and Russian.

The command is `conj`.
"""

NAME = "Conjugo"
AUTHOR = "Guilherme D. Garcia"
WEBSITE = "gdgarcia.ca"


def __getattr__(name: str) -> str:
    """`__version__`, looked up when asked for: importlib.metadata takes longer to load than Python to start."""
    if name != "__version__":
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    from importlib.metadata import PackageNotFoundError, version

    try:
        return version("conjugo")  # PyPI name; the one source is pyproject.toml (uv version --bump)
    except PackageNotFoundError:  # running from a source tree that was never installed
        return "0+unknown"
