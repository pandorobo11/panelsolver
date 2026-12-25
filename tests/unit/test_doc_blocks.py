from textwrap import dedent

from tests.doc_blocks import marked_blocks


def test_marked_block_keeps_every_indented_line_and_skips_options():
    source = dedent(
        """\
        .. example: fmf

        .. code-block:: python
           :linenos:

           if ready:
               run()

          extra()

        Next paragraph.
        """
    )
    assert marked_blocks(source, "example", "python") == {
        "fmf": " if ready:\n     run()\n\nextra()\n\n"
    }
