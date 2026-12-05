"""Conjugo: verb conjugation in the terminal for French, Italian, Spanish, Portuguese, English,
German and Russian.

The command is `conj`.
"""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("conjugo")  # PyPI name; the one source is pyproject.toml (uv version --bump)
except PackageNotFoundError:  # running from a source tree that was never installed
    __version__ = "0+unknown"
NAME = "Conjugo"
AUTHOR = "Guilherme D. Garcia"
WEBSITE = "gdgarcia.ca"
