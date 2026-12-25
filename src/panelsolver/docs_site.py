"""Build and resolve the offline documentation bundled with Panel Solver."""

from __future__ import annotations

import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import warnings
from contextlib import ExitStack
from importlib import resources
from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as distribution_version
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Self

_AUDITED_DOCUMENTATION_BUILD_DEPENDENCIES = (
    ("sphinx", "Sphinx", "9.1.1"),
    ("myst-parser", "MyST", "5.2.1"),
    ("pydata-sphinx-theme", "PyData Sphinx Theme", "0.25.0"),
    ("accessible-pygments", "accessible-pygments", "0.0.5"),
    ("pygments", "Pygments", "2.20.0"),
    ("latex2mathml", "latex2mathml", "3.81.0"),
)


class DocumentationSiteError(RuntimeError):
    """The packaged or editable-checkout documentation cannot be resolved."""


def validate_documentation_page(value: object) -> str:
    """Return one safe wheel-relative HTML page path."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError("documentation page must be a non-empty string")
    text = value.strip()
    if "\\" in text:
        raise ValueError("documentation page must use forward slashes")
    page = PurePosixPath(text)
    if (
        page.is_absolute()
        or PureWindowsPath(text).is_absolute()
        or any(part in {".", ".."} for part in page.parts)
    ):
        raise ValueError("documentation page must be a safe relative path")
    if str(page) != text or page.suffix != ".html":
        raise ValueError("documentation page must be a normalized .html path")
    return text


def _is_hidden(entry: Path) -> bool:
    # Finder and Explorer hide files with a flag instead of a leading dot.
    status = entry.lstat()
    return (
        entry.name.startswith(".")
        or bool(getattr(status, "st_flags", 0) & stat.UF_HIDDEN)
        or bool(getattr(status, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_HIDDEN)
    )


def _references_file(data: bytes, filename: str) -> bool:
    # Match quoted or url() paths, not prose that mentions a similar name.
    name = re.escape(filename.encode())
    return re.search(rb"[\"'(/]" + name + rb"[\"')?#]", data) is not None


def _check_destination(site: Path) -> None:
    if site.is_symlink() or site.is_junction():
        raise RuntimeError(f"Refusing to replace linked documentation site: {site}")
    if not site.exists():
        return
    if not site.is_dir():
        raise RuntimeError(f"Refusing to replace non-directory: {site}")
    for entry in site.iterdir():
        if _is_hidden(entry) and not (entry.name == ".DS_Store" and entry.is_file()):
            raise RuntimeError(f"Refusing to delete hidden entry: {entry}")
        if entry.is_dir() and not entry.is_symlink() and not entry.is_junction():
            _check_destination(entry)


def _publish_site(staged: Path, site: Path) -> None:
    _check_destination(site)
    if not site.exists():
        staged.rename(site)
        return
    # Keep the backup outside the staging directory so it survives even
    # if the filesystem prevents both the install and the rollback.
    backup = staged.parent.with_suffix(".backup")
    site.rename(backup)
    try:
        staged.rename(site)
    except OSError:
        backup.rename(site)
        raise
    try:
        shutil.rmtree(backup)
    except OSError as exc:
        warnings.warn(
            f"Published {site}, but could not remove the previous copy {backup}: {exc}",
            RuntimeWarning,
            stacklevel=2,
        )


def _sphinx_environment() -> dict[str, str]:
    env = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith(("READTHEDOCS", "SPHINX", "LC_"))
        and key not in {"LANG", "LANGUAGE", "DOCUTILSCONFIG", "PYTHONWARNINGS"}
    }
    return {**env, "SOURCE_DATE_EPOCH": "0", "PYTHONUTF8": "1"}


def build_documentation_site(project_root: Path, site_dir: Path) -> None:
    """Build the strict offline site without leaving a partial destination."""
    _verify_audited_build_dependencies()
    project_root = Path(project_root).resolve()
    site_dir = Path(site_dir).absolute()
    _check_destination(site_dir)
    site_dir.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(
        prefix="panelsolver-sphinx-",
        dir=site_dir.parent,
    ) as temporary:
        staged_site = Path(temporary) / "site"
        result = subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                "sphinx",
                "-W",
                "-b",
                "html",
                "-d",
                str(Path(temporary) / "doctrees"),
                str(project_root / "docs"),
                str(staged_site),
            ],
            cwd=temporary,
            check=False,
            env=_sphinx_environment(),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding="utf-8",
            errors="replace",
        )
        if result.returncode or not (staged_site / "index.html").is_file():
            raise RuntimeError(f"Sphinx documentation build failed:\n{result.stdout}")
        # The search runtime embeds both stemmers in language_data.js.
        excluded = {
            ".buildinfo",
            "objects.inv",
            "_static/webpack-macros.html",
            "_static/file.png",
            "_static/base-stemmer.js",
            "_static/english-stemmer.js",
        }
        # Remove development maps and their trailing directives together.
        for source_map in (staged_site / "_static").rglob("*.map"):
            asset = source_map.with_suffix("")
            data = asset.read_bytes()
            marker = b"//#" if asset.suffix == ".js" else b"/*#"
            asset.write_bytes(data.split(marker + b" sourceMappingURL=")[0])
            excluded.add(source_map.relative_to(staged_site).as_posix())
        for name in excluded:
            (staged_site / name).unlink(missing_ok=True)
        removed = {Path(name).name for name in excluded}
        for path in staged_site.rglob("*"):
            if path.suffix in {".html", ".css", ".js"}:
                data = path.read_bytes()
                for filename in removed:
                    if _references_file(data, filename):
                        raise RuntimeError(
                            f"{path} references excluded file {filename}"
                        )
        # Sphinx writes templates and the Pygments stylesheet in native text
        # mode. Keep their audited bytes identical on Windows and Unix.
        for name in (
            "basic.css",
            "documentation_options.js",
            "language_data.js",
            "pygments.css",
        ):
            asset = staged_site / "_static" / name
            asset.write_bytes(asset.read_bytes().replace(b"\r\n", b"\n"))
        for legal_name in ("LICENSE", "THIRD_PARTY_NOTICES.md"):
            shutil.copyfile(project_root / legal_name, staged_site / legal_name)
        shutil.copytree(
            project_root / "THIRD_PARTY_LICENSES",
            staged_site / "THIRD_PARTY_LICENSES",
        )
        _publish_site(staged_site, site_dir)


def _verify_audited_build_dependencies() -> None:
    for (
        distribution,
        display_name,
        expected,
    ) in _AUDITED_DOCUMENTATION_BUILD_DEPENDENCIES:
        try:
            actual = distribution_version(distribution)
        except PackageNotFoundError:
            actual = "not installed"
        if actual != expected:
            raise RuntimeError(
                f"Offline documentation requires audited {display_name} "
                f"{expected}; found {actual}."
            )


def _editable_project_root() -> Path | None:
    package_dir = Path(__file__).resolve().parent
    if package_dir.name != "panelsolver" or package_dir.parent.name != "src":
        return None
    project_root = package_dir.parent.parent
    if (
        (project_root / "pyproject.toml").is_file()
        and (project_root / "docs" / "conf.py").is_file()
        and (project_root / "docs/index.md").is_file()
    ):
        return project_root
    return None


class DocumentationSite:
    """Keep packaged or temporary documentation resources alive for a GUI."""

    def __init__(self) -> None:
        self._resources = ExitStack()
        self._temporary: tempfile.TemporaryDirectory[str] | None = None
        self._root: Path | None = None

    def resolve(self, page: str = "index.html") -> Path:
        page = validate_documentation_page(page)
        target = self._resolve_root().joinpath(*PurePosixPath(page).parts)
        if not target.is_file():
            raise DocumentationSiteError(
                f"Bundled documentation page was not found: {page}"
            )
        return target

    def _resolve_root(self) -> Path:
        if self._root is not None:
            return self._root
        packaged = resources.files("panelsolver").joinpath("_docs_site")
        try:
            candidate: Path | None = Path(
                self._resources.enter_context(resources.as_file(packaged))
            )
        except (FileNotFoundError, ModuleNotFoundError, NotADirectoryError):
            candidate = None
        if (
            candidate is not None
            and candidate.is_dir()
            and (candidate / "index.html").is_file()
        ):
            self._root = candidate
            return candidate

        project_root = _editable_project_root()
        if project_root is None:
            self.close()
            raise DocumentationSiteError(
                "Bundled Panel Solver documentation was not found. "
                "Reinstall the panelsolver wheel."
            )
        self._temporary = tempfile.TemporaryDirectory(prefix="panelsolver-docs-")
        candidate = Path(self._temporary.name) / "site"
        try:
            build_documentation_site(project_root, candidate)
        except Exception as exc:
            self.close()
            raise DocumentationSiteError(
                f"Could not build documentation from the editable checkout: {exc}"
            ) from exc
        self._root = candidate
        return candidate

    def close(self) -> None:
        self._root = None
        self._resources.close()
        if self._temporary is not None:
            self._temporary.cleanup()
            self._temporary = None

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *_args: object) -> None:
        self.close()


__all__ = (
    "DocumentationSite",
    "DocumentationSiteError",
    "build_documentation_site",
    "validate_documentation_page",
)
