"""Build the same offline manual as the wheel in the ignored site directory."""

from pathlib import Path

from panelsolver.docs_site import build_documentation_site

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    build_documentation_site(root, root / "site")
