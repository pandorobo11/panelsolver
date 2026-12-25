"""Read marked examples directly from the manual without building Sphinx."""

import re
from textwrap import dedent


def marked_blocks(source: str, marker: str, language: str) -> dict[str, str]:
    pattern = (
        rf"^\.\. {re.escape(marker)}(?:: ([a-z]+))?\n\n"
        rf"\.\. code-block:: {re.escape(language)}\n(?: +:[^\n]*\n)*\n"
        # rST ends the block at the first unindented line, whatever its indent.
        r"((?: +[^\n]*(?:\n|$)|\n)+)"
    )
    blocks = re.findall(pattern, source, re.MULTILINE)
    assert len(blocks) == source.count(f".. {marker}") > 0
    assert len({name for name, _ in blocks}) == len(blocks)
    return {name: dedent(body) for name, body in blocks}
