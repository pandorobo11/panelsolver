from __future__ import annotations

import os
import re
import shutil
import stat
import subprocess
import tempfile
import tomllib
import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

from panelsolver.docs_site import (
    _AUDITED_DOCUMENTATION_BUILD_DEPENDENCIES,
    DocumentationSite,
    _publish_site,
    _references_file,
    build_documentation_site,
    validate_documentation_page,
)

ROOT = Path(__file__).resolve().parents[2]


def _source_math_counts(markdown: str) -> Counter[str]:
    """Count authored formulas independently of the rendering extension."""
    counts: Counter[str] = Counter()

    def remove_fence(match: re.Match[str]) -> str:
        if match[2].strip() == "math":
            counts["block"] += 1
        return ""

    prose = re.sub(
        r"^\s*(`{3,}|~{3,})([^\n]*)\n.*?^\s*\1\s*$",
        remove_fence,
        markdown,
        flags=re.MULTILINE | re.DOTALL,
    )
    prose = re.sub(r"(`+).*?\1", "", prose, flags=re.DOTALL)
    delimiters = len(re.findall(r"(?<!\\)\$", prose))
    assert delimiters % 2 == 0, "Unpaired inline math delimiter"
    counts["inline"] = delimiters // 2
    return counts


class _ResourceParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.resources: list[str] = []
        self.links: list[str] = []
        self.anchors: list[tuple[str, str, str]] = []
        self.ids: set[str] = set()
        self._anchor: tuple[str, str, list[str]] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if values.get("id"):
            self.ids.add(str(values["id"]))
        if tag == "a" and values.get("href"):
            href = str(values["href"])
            self.links.append(href)
            self._anchor = (href, str(values.get("class", "")), [])
        if tag in {"img", "script", "source"} and values.get("src"):
            self.resources.append(str(values["src"]))
        if (
            tag == "link"
            and "stylesheet" in str(values.get("rel", ""))
            and values.get("href")
        ):
            self.resources.append(str(values["href"]))

    def handle_data(self, data: str) -> None:
        if self._anchor is not None:
            self._anchor[2].append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self._anchor is not None:
            href, class_name, text = self._anchor
            self.anchors.append((href, "".join(text).strip(), class_name))
            self._anchor = None


class DocumentationSiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temporary = tempfile.TemporaryDirectory(prefix="panelsolver docs ünicode ")
        cls.site = Path(cls.temporary.name) / "offline site"
        build_documentation_site(ROOT, cls.site)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.temporary.cleanup()

    def test_navigation_registers_every_document_once(self) -> None:
        index = (ROOT / "docs/index.md").read_text(encoding="utf-8")
        trees = re.findall(
            r"^```\{toctree\}\n(.*?)^```", index, re.MULTILINE | re.DOTALL
        )
        registered = ["index.md"]
        for tree in trees:
            self.assertIn(":hidden:", tree)
            for line in tree.splitlines():
                if line and not line.startswith(":"):
                    match = re.fullmatch(r".+ <([^>]+)>", line)
                    self.assertIsNotNone(match, line)
                    registered.append(match[1] + ".md")
        self.assertEqual(len(registered), len(set(registered)))
        home = _ResourceParser()
        home.feed((self.site / "index.html").read_text(encoding="utf-8"))
        for path in set(registered) - {"index.md"}:
            self.assertIn(Path(path).with_suffix(".html").as_posix(), home.links)
        sources = {
            path.relative_to(ROOT / "docs").as_posix()
            for path in (ROOT / "docs").rglob("*.md")
        }
        self.assertEqual(set(registered), sources)

    def test_offline_search_uses_local_index_without_fetching_results(self) -> None:
        search = (self.site / "search.html").read_text(encoding="utf-8")
        self.assertIn('src="searchindex.js"', search)
        self.assertTrue((self.site / "searchindex.js").is_file())
        options = (self.site / "_static/documentation_options.js").read_text(
            encoding="utf-8"
        )
        self.assertIn("SHOW_SEARCH_SUMMARY: false", options)
        for name in (".buildinfo", ".doctrees", "objects.inv", "genindex.html"):
            self.assertFalse((self.site / name).exists())

    def test_repeated_build_is_byte_identical(self) -> None:
        second = Path(self.temporary.name) / "second"
        second.mkdir()
        (second / ".DS_Store").touch()
        (second / "404.html").touch()
        inherited = {
            "READTHEDOCS": "True",
            "READTHEDOCS_VERSION": "latest",
            "SPHINXOPTS": "-D language=ja",
            "LANGUAGE": "ja",
            "LC_MESSAGES": "ja_JP",
            "DOCUTILSCONFIG": "missing.cfg",
        }
        with (
            patch.dict(os.environ, inherited),
            patch("subprocess.run", wraps=subprocess.run) as run,
        ):
            build_documentation_site(ROOT, second)
        self.assertFalse(inherited.keys() & run.call_args.kwargs["env"].keys())

        def contents(site):
            return {
                path.relative_to(site): path.read_bytes()
                for path in site.rglob("*")
                if path.is_file()
            }

        first_files = contents(self.site)
        second_files = contents(second)
        self.assertEqual(first_files.keys(), second_files.keys())
        for path, data in first_files.items():
            self.assertTrue(data == second_files[path], str(path))

    def test_unsafe_destinations_are_rejected_before_build(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            regular = root / "file"
            regular.touch()
            hidden = root / "hidden"
            (hidden / "sub/.git").mkdir(parents=True)
            for site in (regular, hidden):
                with self.subTest(site=site), patch("subprocess.run") as run:
                    with self.assertRaisesRegex(RuntimeError, "Refusing"):
                        build_documentation_site(ROOT, site)
                    run.assert_not_called()
            self.assertTrue(regular.is_file())
            self.assertTrue((hidden / "sub/.git").is_dir())

    @unittest.skipUnless(
        os.name == "nt" or hasattr(os, "chflags"), "no native hidden flag"
    )
    def test_natively_hidden_file_is_never_deleted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp) / "site"
            note = site / "old/local-notes.txt"
            note.parent.mkdir(parents=True)
            note.touch()
            if os.name == "nt":
                subprocess.run(["attrib", "+H", str(note)], check=True)
            else:
                os.chflags(note, stat.UF_HIDDEN)
            with (
                patch("subprocess.run") as run,
                self.assertRaisesRegex(RuntimeError, "hidden entry"),
            ):
                build_documentation_site(ROOT, site)
            run.assert_not_called()
            self.assertTrue(note.exists())

    def test_backup_cleanup_failure_keeps_the_published_site(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            staged = root / "work/site"
            staged.mkdir(parents=True)
            (staged / "index.html").touch()
            site = root / "manual"
            site.mkdir()
            (site / "old").touch()
            with (
                patch("shutil.rmtree", side_effect=PermissionError("locked")),
                self.assertWarnsRegex(RuntimeWarning, "could not remove"),
            ):
                _publish_site(staged, site)
            self.assertTrue((site / "index.html").exists())
            self.assertTrue((root / "work.backup/old").exists())

    def test_excluded_file_check_matches_references_not_prose(self) -> None:
        for data in (
            b'<img src="_static/file.png">',
            b"url(file.png)",
            b"'file.png?v=1'",
        ):
            with self.subTest(data=data):
                self.assertTrue(_references_file(data, "file.png"))
        for data in (b"Save as profile.png", b"<code>file.png</code>"):
            with self.subTest(data=data):
                self.assertFalse(_references_file(data, "file.png"))

    def test_linked_destination_is_never_replaced(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "target"
            target.mkdir()
            (target / "keep").touch()
            site = root / "site"
            if os.name == "nt":
                subprocess.run(
                    ["cmd", "/c", "mklink", "/J", str(site), str(target)], check=True
                )
            else:
                site.symlink_to(target, target_is_directory=True)
            with (
                patch("subprocess.run") as run,
                self.assertRaisesRegex(RuntimeError, "Refusing"),
            ):
                build_documentation_site(ROOT, site)
            run.assert_not_called()
            self.assertTrue((target / "keep").exists())

    def test_failed_publish_restores_old_site(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / "manual"
            destination.mkdir()
            (destination / "old").touch()
            rename = Path.rename

            def fail_install(source, target):
                if target == destination and (source / "index.html").exists():
                    raise OSError("publish failed")
                return rename(source, target)

            with (
                patch.object(Path, "rename", fail_install),
                self.assertRaisesRegex(OSError, "publish failed"),
            ):
                build_documentation_site(ROOT, destination)
            self.assertEqual(list(destination.iterdir()), [destination / "old"])

    def test_sphinx_warnings_and_invalid_math_leave_destination_intact(self) -> None:
        with tempfile.TemporaryDirectory(prefix="docs source ü ") as temporary:
            root = Path(temporary)
            (root / "docs").mkdir()
            (root / "src").mkdir()
            shutil.copytree(ROOT / "docs/_templates", root / "docs/_templates")
            for path in ("docs/conf.py", "src/panelsolver_docs_math.py"):
                shutil.copyfile(ROOT / path, root / path)
            path = Path("docs/assets/stylesheets")
            shutil.copytree(ROOT / path, root / path)
            for name in ("LICENSE", "THIRD_PARTY_NOTICES.md"):
                shutil.copyfile(ROOT / name, root / name)
            (root / "THIRD_PARTY_LICENSES").mkdir()
            site = root / "site"
            site.mkdir()
            (site / "old").touch()
            for content, message in (
                ("[broken](missing.md)", "missing"),
                ("```math\nx\n\nLost paragraph", r"index\.md:3: Unclosed math fence"),
                (
                    '<script src="_static/english-stemmer.js"></script>',
                    "english-stemmer.js",
                ),
                (r"$\unknowncommand{x}$", "Invalid LaTeX"),
            ):
                (root / "docs/index.md").write_text(
                    "# Test\n\n" + content, encoding="utf-8"
                )
                with (
                    self.subTest(content=content),
                    self.assertRaisesRegex(RuntimeError, message),
                ):
                    build_documentation_site(root, site)
                self.assertEqual(list(site.iterdir()), [site / "old"])

    def test_site_preserves_legal_files(self) -> None:
        self.assertEqual(
            (ROOT / "LICENSE").read_bytes(), (self.site / "LICENSE").read_bytes()
        )
        self.assertEqual(
            (ROOT / "THIRD_PARTY_NOTICES.md").read_bytes(),
            (self.site / "THIRD_PARTY_NOTICES.md").read_bytes(),
        )
        for license_file in (ROOT / "THIRD_PARTY_LICENSES").iterdir():
            with self.subTest(license_file=license_file.name):
                packaged = self.site / "THIRD_PARTY_LICENSES" / license_file.name
                self.assertTrue(packaged.is_file())
                self.assertEqual(license_file.read_bytes(), packaged.read_bytes())

    def test_site_excludes_developer_history(self) -> None:
        self.assertFalse((self.site / "devdocs").exists())
        self.assertFalse((self.site / "history").exists())

    def test_audited_build_dependency_versions_are_exact_and_current(self) -> None:
        with (ROOT / "pyproject.toml").open("rb") as stream:
            project = tomllib.load(stream)
        for name, _label, version in _AUDITED_DOCUMENTATION_BUILD_DEPENDENCIES:
            requirement = f"{name}=={version}"
            with self.subTest(requirement=requirement):
                self.assertIn(requirement, project["dependency-groups"]["docs"])
                self.assertIn(requirement, project["build-system"]["requires"])

    def test_unaudited_dependency_versions_fail_before_documentation_build(
        self,
    ) -> None:
        audited = {
            name: version
            for name, _label, version in _AUDITED_DOCUMENTATION_BUILD_DEPENDENCIES
        }
        for changed, expected in audited.items():
            versions = {**audited, changed: f"{expected}+unaudited"}
            with (
                self.subTest(dependency=changed),
                tempfile.TemporaryDirectory() as temporary,
                patch(
                    "panelsolver.docs_site.distribution_version",
                    side_effect=versions.__getitem__,
                ),
                self.assertRaisesRegex(RuntimeError, "requires audited"),
            ):
                build_documentation_site(ROOT, Path(temporary) / "site")

    def test_html_and_css_require_no_network_resources(self) -> None:
        for html in self.site.rglob("*.html"):
            parser = _ResourceParser()
            parser.feed(html.read_text(encoding="utf-8"))
            referenced = set()
            for value in parser.resources:
                with self.subTest(page=html.relative_to(self.site), resource=value):
                    split = urlsplit(value)
                    self.assertEqual("", split.scheme)
                    self.assertEqual("", split.netloc)
                    target = html.parent / unquote(split.path)
                    self.assertTrue(target.is_file(), target)
                    referenced.add(target.resolve())
            for required in (
                "_static/panelsolver-docs.css",
                "_static/styles/pydata-sphinx-theme.css",
            ):
                self.assertIn((self.site / required).resolve(), referenced, str(html))
        for css in self.site.rglob("*.css"):
            for value in re.findall(r"url\(([^)]+)\)", css.read_text(encoding="utf-8")):
                value = value.strip(" \t\"'")
                if not value or value.startswith(("data:", "#")):
                    continue
                with self.subTest(
                    stylesheet=css.relative_to(self.site), resource=value
                ):
                    split = urlsplit(value)
                    self.assertEqual("", split.scheme)
                    self.assertEqual("", split.netloc)
                    self.assertTrue((css.parent / unquote(split.path)).is_file())

    def test_internal_links_resolve_from_file_urls(self) -> None:
        parsed: dict[Path, _ResourceParser] = {}
        for html in self.site.rglob("*.html"):
            parser = _ResourceParser()
            parser.feed(html.read_text(encoding="utf-8"))
            parsed[html.resolve()] = parser
        for html, parser in parsed.items():
            for value in parser.links:
                split = urlsplit(value)
                if split.scheme or split.netloc:
                    continue
                target = (
                    html
                    if not split.path
                    else (html.parent / unquote(split.path)).resolve()
                )
                with self.subTest(
                    page=html.relative_to(self.site.resolve()),
                    link=value,
                ):
                    self.assertTrue(target.is_file(), target)
                    if split.fragment and target.suffix == ".html":
                        self.assertIn(unquote(split.fragment), parsed[target].ids)

    def assert_rendered_math(self, source: str, html: str) -> None:
        formulas = re.findall(r"<math\b.*?</math>", html, flags=re.DOTALL)
        displays: Counter[str] = Counter()
        for formula in formulas:
            element = ElementTree.fromstring(formula)
            displays[element.attrib["display"]] += 1
            self.assertFalse(
                any(node.tag.rsplit("}", 1)[-1] == "merror" for node in element.iter()),
                formula,
            )
            text = "".join(element.itertext()).strip()
            self.assertTrue(text, formula)
            self.assertNotRegex(text, r"\\[A-Za-z]+", formula)
            self.assertNotRegex(
                text, r"(?i)(undefined control sequence|parse\s*error)", formula
            )
        self.assertEqual(_source_math_counts(source), displays)
        self.assertNotIn("<{http://www.w3.org/1998/Math/MathML}", html)

    def test_math_is_prerendered_as_self_contained_mathml(self) -> None:
        for source in (ROOT / "docs").rglob("*.md"):
            relative = source.relative_to(ROOT / "docs").with_suffix(".html")
            html = (self.site / relative).read_text(encoding="utf-8")
            with self.subTest(page=relative):
                self.assert_rendered_math(source.read_text(encoding="utf-8"), html)
                self.assertNotIn("mathjax", html.casefold())

    def test_page_validation_accepts_only_normalized_relative_html(self) -> None:
        self.assertEqual(
            "methods/fmf.html",
            validate_documentation_page(" methods/fmf.html "),
        )
        for value in (
            None,
            "",
            "/index.html",
            "C:\\index.html",
            "../index.html",
            "solvers/../index.html",
            "solvers\\index.html",
            "solvers//fmf.html",
            "methods/fmf.md",
        ):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_documentation_page(value)

    def test_editable_fallback_keeps_temporary_site_alive_until_close(self) -> None:
        site = DocumentationSite()
        # The class fixture already exercises the real strict build. Reuse its
        # files here so this case isolates editable-site lifetime and cleanup.
        with patch(
            "panelsolver.docs_site.build_documentation_site",
            side_effect=lambda _project, target: shutil.copytree(self.site, target),
        ):
            index = site.resolve()
        root = index.parent
        self.assertTrue(index.is_file())
        self.assertEqual(root, site.resolve().parent)
        self.assertTrue(site.resolve("methods/hypersonic.html").is_file())
        self.assertTrue(site.resolve("reference/fmf-case-table.html").is_file())
        site.close()
        self.assertFalse(root.exists())


if __name__ == "__main__":
    unittest.main()
