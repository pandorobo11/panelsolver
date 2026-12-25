from __future__ import annotations

import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from panelsolver.app.cli import build_parser as build_product_parser
from panelsolver.app.cli import parse_case_ids
from panelsolver.app.csv_writer import CSV_ENCODING
from panelsolver.app.runtime import DEFAULT_CHECKPOINT_CASES
from panelsolver.cli import build_parser as build_panel_solver_parser
from panelsolver.cli import main as panel_solver_main
from panelsolver.domains.fmf import CLI_POLICY as FMF_CLI_POLICY
from panelsolver.domains.fmf import read_cases as read_fmf_cases
from panelsolver.domains.hypersonic import (
    CLI_POLICY as HYPERSONIC_CLI_POLICY,
)
from panelsolver.domains.hypersonic import read_cases as read_hypersonic_cases
from tests.current_case_fixtures import read_current_cases

INPUTS = Path(__file__).parents[1] / "fixtures" / "phase1" / "inputs"


def build_fmf_parser():
    return build_product_parser(FMF_CLI_POLICY)


def build_hypersonic_parser():
    return build_product_parser(HYPERSONIC_CLI_POLICY)


def fmf_main(argv: list[str]) -> int:
    return panel_solver_main(["fmf", *argv])


def hypersonic_main(argv: list[str]) -> int:
    return panel_solver_main(["hypersonic", *argv])


class PanelSolverCliTests(unittest.TestCase):
    def test_help_names_flow_domains_and_delegated_program(self) -> None:
        with patch.dict(os.environ, {"COLUMNS": "80"}):
            help_text = build_panel_solver_parser().format_help()
            self.assertIn("usage: panelsolver", help_text.casefold())
            self.assertIn("fmf", help_text)
            self.assertIn("hypersonic", help_text)
            for domain, description in (
                ("fmf", "Sentman free-molecular-flow model"),
                ("hypersonic", "hypersonic panel models"),
            ):
                with self.subTest(domain=domain):
                    stdout = io.StringIO()
                    with contextlib.redirect_stdout(stdout):
                        with self.assertRaises(SystemExit) as caught:
                            panel_solver_main([domain, "--help"])
                    self.assertEqual(0, caught.exception.code)
                    delegated = stdout.getvalue()
                    self.assertIn(f"usage: panelsolver {domain}", delegated.casefold())
                    self.assertIn(description, delegated)
                    self.assertIn("Input cases file (.csv/.xlsx/.xlsm)", delegated)
                    for option in (
                        "--cases",
                        "--checkpoint-every-cases",
                        "--verbose",
                        "--plain",
                        "--debug",
                    ):
                        self.assertIn(option, delegated)
                    for subcommand in ("sectional-loads", "sectional-cp"):
                        self.assertIn(subcommand, delegated)
                        self.assertIn(
                            f"panelsolver {domain} {subcommand} --help", delegated
                        )

    def test_no_arguments_print_help_and_missing_domain_is_a_usage_error(
        self,
    ) -> None:
        stdout = io.StringIO()
        with patch.dict(os.environ, {"COLUMNS": "80"}):
            with contextlib.redirect_stdout(stdout):
                self.assertEqual(0, panel_solver_main([]))
        self.assertIn("usage: panelsolver", stdout.getvalue().casefold())
        self.assertIn("{fmf,hypersonic}", stdout.getvalue())

        for arguments in (["--plain"], ["--plain", "--verbose"]):
            with self.subTest(arguments=arguments):
                stderr = io.StringIO()
                with contextlib.redirect_stderr(stderr):
                    with self.assertRaises(SystemExit) as caught:
                        panel_solver_main(arguments)
                self.assertEqual(2, caught.exception.code)
                self.assertIn("a solver is required", stderr.getvalue())

    def test_default_checkpoint_and_explicit_empty_case_selection(self) -> None:
        for builder in (build_fmf_parser, build_hypersonic_parser):
            with self.subTest(builder=builder.__name__):
                parser = builder()
                parsed = parser.parse_args(["--input", "cases.csv"])
                self.assertEqual(
                    DEFAULT_CHECKPOINT_CASES, parsed.checkpoint_every_cases
                )
                with contextlib.redirect_stderr(io.StringIO()):
                    with self.assertRaises(SystemExit) as caught:
                        parser.parse_args(["--input", "cases.csv", "--cases"])
                self.assertEqual(2, caught.exception.code)

    def test_case_selector_keeps_comma_space_and_empty_contract(self) -> None:
        self.assertEqual({"a", "b", "c"}, parse_case_ids(["a,b", " c "]))
        self.assertIsNone(parse_case_ids(None))
        self.assertIsNone(parse_case_ids([]))
        self.assertIsNone(parse_case_ids([" , "]))

    def test_empty_selector_stops_before_run_or_output(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "cases.csv"
            read_current_cases(read_fmf_cases, INPUTS / "fmfsolver_cases.csv").to_csv(
                path, index=False
            )
            with (
                patch("panelsolver.app.cli.run_and_write_product_cases") as run,
                contextlib.redirect_stderr(io.StringIO()) as stderr,
            ):
                status = fmf_main(["-i", str(path), "--cases", " , ", "--plain"])
            run.assert_not_called()
            self.assertEqual(1, status)
            self.assertEqual("Error: No cases selected.", stderr.getvalue().strip())
            self.assertEqual([path], list(path.parent.iterdir()))

    def test_result_columns_stop_before_run_or_output(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "cases.csv"
            frame = read_current_cases(read_fmf_cases, INPUTS / "fmfsolver_cases.csv")
            frame.assign(scope="note", CD=1).to_csv(path, index=False)
            with (
                patch("panelsolver.app.cli.run_and_write_product_cases") as run,
                contextlib.redirect_stderr(io.StringIO()) as stderr,
            ):
                status = fmf_main(["-i", str(path), "--plain"])
            run.assert_not_called()
            self.assertEqual(1, status)
            self.assertIn("Rename ['CD', 'scope']", stderr.getvalue())
            self.assertEqual([path], list(path.parent.iterdir()))

    def test_argument_errors_and_unknown_cases_keep_exit_boundaries(self) -> None:
        for domain in ("fmf", "hypersonic"):
            for option, value in (
                ("--workers", "0"),
                ("--checkpoint-every-cases", "-1"),
            ):
                with (
                    self.subTest(domain=domain, option=option),
                    contextlib.redirect_stderr(io.StringIO()),
                ):
                    with self.assertRaises(SystemExit) as caught:
                        panel_solver_main([domain, "--input", "x", option, value])
                    self.assertEqual(2, caught.exception.code)

        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "cases.csv"
            frame = (
                read_current_cases(read_fmf_cases, INPUTS / "fmfsolver_cases.csv")
                .iloc[[0]]
                .copy()
            )
            frame.to_csv(input_path, index=False)
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                self.assertEqual(
                    1,
                    fmf_main(
                        [
                            "--input",
                            str(input_path),
                            "--output",
                            str(input_path),
                            "--checkpoint-every-cases",
                            "0",
                        ]
                    ),
                )
            self.assertIn("Error:", stderr.getvalue())
            self.assertIn("protected path", stderr.getvalue())
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                self.assertEqual(
                    1,
                    fmf_main(
                        [
                            "--input",
                            str(input_path),
                            "--cases",
                            "missing",
                            "--checkpoint-every-cases",
                            "0",
                        ]
                    ),
                )
            self.assertIn("Unknown case_id", stderr.getvalue())

            with self.assertRaisesRegex(ValueError, "Unknown case_id"):
                fmf_main(
                    [
                        "--input",
                        str(input_path),
                        "--cases",
                        "missing",
                        "--debug",
                    ]
                )

    def test_selected_cases_retain_input_order_not_option_order(self) -> None:
        products = (
            (
                fmf_main,
                read_fmf_cases,
                "fmfsolver_cases.csv",
                ("fmf_zero_plate", "fmf_mode_b_offset"),
            ),
            (
                hypersonic_main,
                read_hypersonic_cases,
                "newtsolver_cases.csv",
                ("newt_zero_newtonian", "newt_modified_offset"),
            ),
        )
        for main, reader, filename, case_ids in products:
            frame = read_current_cases(reader, INPUTS / filename).iloc[[0, 1]].copy()
            with (
                self.subTest(filename=filename),
                tempfile.TemporaryDirectory() as temp_dir,
            ):
                root = Path(temp_dir)
                frame["save_vtp_on"] = 0
                input_path = root / "cases.csv"
                output = root / "results.csv"
                frame.to_csv(input_path, index=False)
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(
                        0,
                        main(
                            [
                                "--input",
                                str(input_path),
                                "--output",
                                str(output),
                                "--cases",
                                f"{case_ids[1]},{case_ids[0]}",
                                "--checkpoint-every-cases",
                                "0",
                            ]
                        ),
                    )
                import pandas as pd

                summary = pd.read_csv(output, encoding=CSV_ENCODING)
                self.assertEqual(
                    list(case_ids),
                    summary.loc[summary["scope"] == "total", "case_id"].tolist(),
                )

    def test_output_cannot_overwrite_stl_of_unselected_case(self) -> None:
        products = (
            (fmf_main, read_fmf_cases, "fmfsolver_cases.csv"),
            (hypersonic_main, read_hypersonic_cases, "newtsolver_cases.csv"),
        )
        for main, reader, filename in products:
            frame = read_current_cases(reader, INPUTS / filename).iloc[[0, 1]].copy()
            with (
                self.subTest(filename=filename),
                tempfile.TemporaryDirectory() as temp_dir,
            ):
                root = Path(temp_dir)
                unselected_stl = root / "unselected.stl"
                first_stl = str(frame.iloc[1]["stl_path"]).split(";")[0].strip()
                unselected_stl.write_bytes(
                    (INPUTS / first_stl).read_bytes()
                    if not Path(first_stl).is_absolute()
                    else Path(first_stl).read_bytes()
                )
                original = unselected_stl.read_bytes()
                frame.iloc[1, frame.columns.get_loc("stl_path")] = str(unselected_stl)
                frame["save_vtp_on"] = 0
                input_path = root / "cases.csv"
                frame.to_csv(input_path, index=False)
                stderr = io.StringIO()
                with (
                    patch("panelsolver.app.cli.run_and_write_product_cases") as run,
                    contextlib.redirect_stderr(stderr),
                    contextlib.redirect_stdout(io.StringIO()),
                ):
                    exit_code = main(
                        [
                            "--input",
                            str(input_path),
                            "--cases",
                            str(frame.iloc[0]["case_id"]),
                            "--output",
                            str(unselected_stl),
                            "--plain",
                        ]
                    )
                self.assertEqual(1, exit_code)
                run.assert_not_called()
                self.assertEqual(original, unselected_stl.read_bytes())
                self.assertIn("collision", stderr.getvalue())

    def test_checkpoint_option_reaches_runtime(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "cases.csv"
            output_path = root / "results.csv"
            frame = (
                read_current_cases(read_fmf_cases, INPUTS / "fmfsolver_cases.csv")
                .iloc[[0]]
                .copy()
            )
            frame["save_vtp_on"] = 0
            frame.to_csv(input_path, index=False)
            for value in (0, 37):
                with (
                    self.subTest(value=value),
                    patch("panelsolver.app.cli.run_and_write_product_cases") as run,
                ):
                    self.assertEqual(
                        0,
                        fmf_main(
                            [
                                "--input",
                                str(input_path),
                                "--output",
                                str(output_path),
                                "--checkpoint-every-cases",
                                str(value),
                            ]
                        ),
                    )
                    self.assertEqual(
                        value,
                        run.call_args.kwargs["checkpoint_every_cases"],
                    )
                    self.assertEqual(value > 0, run.call_args.kwargs["log_snapshots"])
                    self.assertEqual(
                        (root / "outputs").resolve(),
                        run.call_args.kwargs["vtp_dir"],
                    )


if __name__ == "__main__":
    unittest.main()
