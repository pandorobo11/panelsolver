#!/usr/bin/env python3
"""Smoke the frozen command surface from an installed wheel outside the repo."""

from __future__ import annotations

import argparse
import copy
import csv
import importlib
import importlib.metadata
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import tomllib
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pyvista as pv

from panelsolver.app import match_artifact_case
from panelsolver.app.csv_writer import CSV_ENCODING
from panelsolver.domains import fmf, hypersonic

EXPECTED_ENTRY_POINTS = {
    "panelsolver": "panelsolver.cli:main",
    "panelsolver-gui": "panelsolver.gui:main",
}

_TUNING_PREFIXES = ("PANELSOLVER_",)
_EXPECTED_GUI_HELP_MENU = ("Documentation", "", "About")


def _smoke_high_level_api(staging: Path, inputs: Path) -> None:
    import panelsolver
    from panelsolver import (
        FMFCase,
        HypersonicCase,
        ResolvedAttitude,
        SolveResult,
        resolve_attitude,
        solve_fmf,
        solve_hypersonic,
    )
    from panelsolver.postprocess import SectionalLoads, compute_sectional_loads

    expected_surface = (
        "FMFCase",
        "HypersonicCase",
        "ResolvedAttitude",
        "SolveResult",
        "resolve_attitude",
        "solve_fmf",
        "solve_hypersonic",
    )
    if panelsolver.__all__ != expected_surface:
        raise RuntimeError(f"unexpected stable API surface: {panelsolver.__all__!r}")
    if hasattr(panelsolver, "SentmanCase") or hasattr(panelsolver, "solve_sentman"):
        raise RuntimeError("removed package-root Sentman API aliases remain")
    if not isinstance(resolve_attitude(0.0, 0.0), ResolvedAttitude):
        raise TypeError("resolve_attitude returned an unexpected stable API type")

    common = {
        "stl_paths": (inputs / "stl" / "plate.stl",),
        "stl_scale_m_per_unit": 1.0,
        "attitude": resolve_attitude(0.0, 0.0),
        "Aref_m2": 1.0,
        "moment_reference_stl_m": (0.0, 0.0, 0.0),
        "Lref_Cl_m": 1.0,
        "Lref_Cm_m": 1.0,
        "Lref_Cn_m": 1.0,
    }
    work = staging / "high-level-api"
    work.mkdir()
    previous = Path.cwd()
    os.chdir(work)
    try:
        fmf = solve_fmf(
            FMFCase(
                case_id="api_fmf",
                **common,
                speed_ratio=5.0,
                translational_temperature_k=300.0,
                wall_temperature_k=300.0,
            )
        )
        hypersonic = solve_hypersonic(
            HypersonicCase(
                case_id="api_hypersonic",
                **common,
                mach=6.0,
                gamma=1.4,
            )
        )
    finally:
        os.chdir(previous)
    if not isinstance(fmf, SolveResult) or not isinstance(hypersonic, SolveResult):
        raise TypeError("high-level solve returned an unexpected type")
    if list(work.iterdir()):
        raise RuntimeError("high-level in-memory solve wrote filesystem artifacts")
    for result in (fmf, hypersonic):
        if result.local_loads.n_faces < 1 or len(result.case_signature) != 64:
            raise RuntimeError("high-level solve result is incomplete")
        sectional = compute_sectional_loads(
            result,
            axis_origin_stl_m=(0.0, 0.0, 0.0),
            axis_direction_stl=(0.0, 1.0, 0.0),
            bin_count=5,
        )
        if (
            not isinstance(sectional, SectionalLoads)
            or sectional.case_signature != result.case_signature
            or not sectional.spec.covers_selected_geometry
        ):
            raise RuntimeError("installed sectional API returned incomplete context")
        np.testing.assert_allclose(
            sectional.total.force_coeff_stl.sum(axis=0),
            result.coefficients.force_coeff_stl,
            rtol=1e-12,
            atol=1e-14,
        )


def _smoke_sectional_cli(
    staging: Path, inputs: Path, environment: dict[str, str]
) -> None:
    """Exercise installed sectional commands without any intermediate artifacts."""
    root = staging / "sectional-cli"
    root.mkdir()
    definitions = root / "sections.csv"
    definitions.write_text(
        "section_id,origin_x_stl_m,origin_y_stl_m,origin_z_stl_m,"
        "direction_x_stl,direction_y_stl,direction_z_stl,bin_count\n"
        "001,0,0,0,0,1,0,3\noblique,0,0,0,1,1,1,4\n",
        encoding="utf-8",
    )
    cp_definitions = root / "cp-sections.csv"
    cp_definitions.write_text(
        "section_id,origin_x_stl_m,origin_y_stl_m,origin_z_stl_m,"
        "direction_x_stl,direction_y_stl,direction_z_stl,section_count\n"
        "001,0,0,0,0,1,0,3\noblique,0,0,0,1,1,1,2\n",
        encoding="utf-8",
    )
    command = _command_path("panelsolver")
    for domain, product, module in (
        ("fmf", "fmfsolver", fmf),
        ("hypersonic", "newtsolver", hypersonic),
    ):
        help_result = subprocess.run(
            [command, domain, "sectional-loads", "--help"],
            cwd=root,
            capture_output=True,
            text=True,
            env=environment,
            check=True,
        )
        if "--sections" not in help_result.stdout or "STL" not in help_result.stdout:
            raise RuntimeError(f"installed {domain} sectional help is incomplete")
        frame = module.read_cases(inputs / f"{product}_cases.csv").iloc[:2].copy()
        unused_output = root / "outputs"
        case_path = root / f"{domain}-cases.csv"
        frame.to_csv(case_path, index=False)
        output = root / f"{domain}-sections.csv"
        completed = subprocess.run(
            [
                command,
                domain,
                "sectional-loads",
                "-i",
                str(case_path),
                "-d",
                str(definitions),
                "-o",
                str(output),
                "--plain",
            ],
            cwd=root,
            capture_output=True,
            text=True,
            env=environment,
            check=False,
        )
        if completed.returncode or not output.is_file():
            raise RuntimeError(
                f"installed {domain} sectional run failed: {completed.stderr}"
            )
        with output.open(encoding=CSV_ENCODING, newline="") as stream:
            rows = list(csv.DictReader(stream))
        expected_rows = sum(
            7 * (1 + len(str(row["stl_path"]).split(";")))
            for row in frame.to_dict(orient="records")
        )
        if (
            len(rows) != expected_rows
            or {row["section_id"] for row in rows} != {"001", "oblique"}
            or {row["batch_status"] for row in rows} != {"completed"}
            or len({(row["case_id"], row["section_id"]) for row in rows})
            != 2 * len(frame)
            or unused_output.exists()
        ):
            raise RuntimeError(f"installed {domain} sectional result contract failed")
        cp_help = subprocess.run(
            [command, domain, "sectional-cp", "--help"],
            cwd=root,
            capture_output=True,
            text=True,
            env=environment,
            check=True,
        )
        if "sectional-cp" not in cp_help.stdout or "--sections" not in cp_help.stdout:
            raise RuntimeError(f"installed {domain} sectional Cp help is incomplete")
        cp_output = root / f"{domain}-sectional-cp.csv"
        completed = subprocess.run(
            [
                command,
                domain,
                "sectional-cp",
                "-i",
                str(case_path),
                "-d",
                str(cp_definitions),
                "-o",
                str(cp_output),
                "--plain",
            ],
            cwd=root,
            capture_output=True,
            text=True,
            env=environment,
            check=False,
        )
        if completed.returncode or not cp_output.is_file():
            raise RuntimeError(
                f"installed {domain} sectional Cp run failed: {completed.stderr}"
            )
        with cp_output.open(encoding=CSV_ENCODING, newline="") as stream:
            reader = csv.DictReader(stream)
            cp_rows = list(reader)
            cp_columns = tuple(reader.fieldnames or ())
        expected_planes = {
            (str(case_id), section_id, str(index))
            for case_id in frame["case_id"]
            for section_id, count in (("001", 3), ("oblique", 2))
            for index in range(count)
        }
        if (
            not {"x0_stl_m", "z1_stl_m", "scalar_name", "scalar_value"}
            <= set(cp_columns)
            or {row["batch_status"] for row in cp_rows} != {"completed"}
            or {
                (row["case_id"], row["section_id"], row["plane_index"])
                for row in cp_rows
            }
            != expected_planes
            or not any(row["plane_status"] == "ok" for row in cp_rows)
            or unused_output.exists()
        ):
            raise RuntimeError(f"installed {domain} sectional Cp contract failed")


def _smoke_gui_entrypoint(staging: Path) -> None:
    from PySide6 import QtCore, QtWidgets
    from shiboken6 import delete

    from panelsolver import gui as gui_module
    from panelsolver.app.gui_bootstrap import _application_icon, create_main_window
    from panelsolver.app.main_window import MainWindow

    class OffscreenViewer(QtWidgets.QWidget):
        log_message = QtCore.Signal(str)
        save_selected_images_requested = QtCore.Signal()

        def open_vtp(self) -> None:
            pass

        def load_vtp(self, *_args) -> None:
            pass

        def clear_view(self) -> None:
            pass

        def set_artifact_view_state(self, *_args) -> None:
            pass

        def invalidate_vtp_artifact(self, _path: str) -> None:
            pass

        def set_case_rows(self, *_args) -> None:
            pass

        def set_selected_case_rows(self, *_args) -> None:
            pass

        def set_input_path(self, *_args) -> None:
            pass

        def save_images_for_case_rows(self, *_args) -> None:
            pass

    _application = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    if _application_icon().isNull():
        raise RuntimeError("installed wheel application icon is not loadable")
    entry = next(
        item
        for item in importlib.metadata.distribution("panelsolver").entry_points
        if item.group == "console_scripts" and item.name == "panelsolver-gui"
    )
    launcher = entry.load()
    expected = {
        "fmf": ("fmf", "sentman", "Panel Solver — FMF"),
        "hypersonic": (
            "hypersonic",
            "hypersonic",
            "Panel Solver — Hypersonic",
        ),
    }
    constructed: list[tuple[str, str, str]] = []

    def verify_help_menu(window, *, identity: str) -> None:
        actions = tuple(action.text() for action in window.help_menu.actions())
        if actions != _EXPECTED_GUI_HELP_MENU:
            raise RuntimeError(f"{identity} GUI Help menu changed: {actions!r}")

    def construct(spec, argv):
        if len(argv) != 1:
            raise RuntimeError(
                f"Panel Solver GUI leaked dispatcher arguments: {argv!r}"
            )
        window = create_main_window(
            spec,
            window_factory=lambda selected: MainWindow(
                selected,
                viewer_panel=OffscreenViewer(),
            ),
        )
        constructed.append((spec.product_id, spec.model_id, window.windowTitle()))
        try:
            verify_help_menu(window, identity="Panel Solver")
            _smoke_sectional_gui(window, staging, spec.product_id, _application)
        finally:
            dialog = window.sectional_dialog
            if dialog is not None and dialog.is_running():
                dialog.cancel_run()
                _wait_for_gui_idle(dialog, _application)
            window.close()
            delete(window)
        return 0

    original = gui_module.run_gui
    gui_module.run_gui = construct
    try:
        for domain in expected:
            if launcher([domain]) != 0:
                raise RuntimeError(f"Panel Solver GUI {domain} launcher failed")
    finally:
        gui_module.run_gui = original
    if constructed != list(expected.values()):
        raise RuntimeError(f"Panel Solver GUI identity changed: {constructed!r}")


def _wait_for_gui_idle(dialog, application) -> None:
    deadline = time.monotonic() + 60
    while dialog.is_running():
        application.processEvents()
        if time.monotonic() >= deadline:
            raise RuntimeError("installed sectional GUI did not finish worker cleanup")
        time.sleep(0.005)
    application.processEvents()


def _smoke_sectional_gui(window, staging: Path, domain: str, application) -> None:
    """Real installed adapters/workers; only the OpenGL viewer is substituted."""
    root = staging / "sectional-cli"
    if not window.cases_panel.load_input_file(root / f"{domain}-cases.csv"):
        raise RuntimeError(f"installed {domain} GUI could not open sectional cases")
    window.cases_panel.case_table.clearSelection()
    window.open_sectional_loads()
    dialog = window.sectional_dialog
    if dialog is None or not dialog.load_definitions(root / "sections.csv"):
        raise RuntimeError(f"installed {domain} GUI could not open definitions")
    dialog.definition_table.clearSelection()
    output = root / f"{domain}-gui-sections.csv"
    if not dialog.start_run(output):
        raise RuntimeError(f"installed {domain} GUI did not start sectional batch")
    _wait_for_gui_idle(dialog, application)
    with output.open(encoding=CSV_ENCODING, newline="") as stream:
        actual = list(csv.DictReader(stream))
    with (root / f"{domain}-sections.csv").open(
        encoding=CSV_ENCODING, newline=""
    ) as stream:
        expected = list(csv.DictReader(stream))
    if actual != expected:
        raise RuntimeError(f"installed {domain} GUI and CLI sectional results differ")


def _smoke_subprocess_environment(staging: Path) -> dict[str, str]:
    environment = {
        name: value
        for name, value in os.environ.items()
        if not name.startswith(_TUNING_PREFIXES)
    }
    cache_root = staging / "subprocess-cache"
    cache_paths = {
        "XDG_CACHE_HOME": cache_root / "xdg",
        "MPLCONFIGDIR": cache_root / "matplotlib",
        "PYVISTA_USERDATA_PATH": cache_root / "pyvista",
        "LOCALAPPDATA": cache_root / "local-app-data",
    }
    for path in cache_paths.values():
        path.mkdir(parents=True, exist_ok=True)
    environment.update(
        {
            "COLUMNS": "80",
            "LINES": "24",
            "QT_QPA_PLATFORM": "offscreen",
            **{name: str(path) for name, path in cache_paths.items()},
        }
    )
    return environment


def _command_path(name: str) -> Path:
    scripts = Path(sys.executable).parent
    suffix = ".exe" if sys.platform == "win32" else ""
    return scripts / f"{name}{suffix}"


def _prepare_current_inputs(inputs: Path) -> None:
    """Remove the retired columns from staged historical sample evidence."""
    for historical_npz in inputs.rglob("*.npz"):
        historical_npz.unlink()
    for path in (inputs / "fmfsolver_cases.csv", inputs / "newtsolver_cases.csv"):
        with path.open(encoding=CSV_ENCODING, newline="") as stream:
            reader = csv.DictReader(stream)
            rows = list(reader)
            columns = [
                name
                for name in (reader.fieldnames or ())
                if name not in {"save_npz_on", "out_dir"}
            ]
        with path.open("w", encoding=CSV_ENCODING, newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=columns, lineterminator="\n")
            writer.writeheader()
            writer.writerows({name: row[name] for name in columns} for row in rows)


def _prepare_current_excel_inputs(inputs: Path) -> dict[str, dict[str, Path]]:
    prepared: dict[str, dict[str, Path]] = {}
    for product in ("fmfsolver", "newtsolver"):
        source = inputs / f"{product}_cases.csv"
        frame = pd.read_csv(source, encoding=CSV_ENCODING).iloc[[0]].copy()
        frame["save_vtp_on"] = 0
        xlsx = inputs / f"{product}_cases.xlsx"
        xlsm = inputs / f"{product}_cases.xlsm"
        frame.to_excel(xlsx, index=False, engine="openpyxl")
        shutil.copyfile(xlsx, xlsm)
        prepared[product] = {".xlsx": xlsx, ".xlsm": xlsm}
    return prepared


def _load_phase1_comparator(repository: Path):
    script = repository / "scripts" / "generate_phase1_goldens.py"
    spec = importlib.util.spec_from_file_location("installed_wheel_comparator", script)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load Phase 1 semantic comparator")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _record_array(record: dict[str, object]) -> np.ndarray:
    return np.asarray(record["values"]).reshape(record["shape"])


def _float_array_record(value: np.ndarray) -> dict[str, object]:
    array = np.asarray(value)
    return {
        "dtype": f"float{array.dtype.itemsize * 8}",
        "shape": list(array.shape),
        "values": array.tolist(),
    }


def _current_expected_columns(historical: list[str]) -> list[str]:
    """Migrate frozen historical schema names under ADRs 0017 and 0021."""
    columns: list[str] = []
    for name in historical:
        if name in {"save_npz_on", "npz_path", "out_dir"}:
            continue
        if name == "alpha_t_deg_resolved":
            columns.append("alpha_stability_deg")
        elif name == "beta_t_deg_resolved":
            columns.extend(f"velocity_hat_{axis}_stl" for axis in "xyz")
        else:
            columns.append(name)
    return columns


def _expected_direction_fields(golden: dict[str, object]) -> dict[str, float]:
    velocity = _record_array(golden["npz"]["arrays"]["Vhat_stl"]).reshape(3)
    return {
        f"velocity_hat_{axis}_stl": float(value)
        for axis, value in zip("xyz", velocity, strict=True)
    }


def _current_expected_csv_rows(golden: dict[str, object]) -> list[dict[str, object]]:
    rows = []
    for original in golden["csv"]["rows"]:
        row = {
            name: value
            for name, value in original.items()
            if name not in {"save_npz_on", "npz_path", "out_dir", "beta_t_deg_resolved"}
        }
        row["alpha_stability_deg"] = row.pop("alpha_t_deg_resolved")
        row.update(_expected_direction_fields(golden))
        rows.append(row)
    return rows


def _current_expected_vtp(product: str, golden: dict[str, object]) -> dict[str, object]:
    expected = copy.deepcopy(golden["vtp"])
    # Preserve the historical numerical evidence; migrate only its in-memory
    # schema, including the original angle provenance newly exported to VTP.
    fields = expected["field_data"]
    fields["alpha_stability_deg"] = fields.pop("alpha_t_deg_resolved")
    del fields["beta_t_deg_resolved"]
    for name, value in {
        **_expected_direction_fields(golden),
        "alpha_deg": golden["normalized_input"]["alpha_deg"],
        "beta_or_bank_deg": golden["normalized_input"]["beta_or_bank_deg"],
    }.items():
        fields[name] = _float_array_record(np.asarray([value], dtype=np.float64))
    cell_data = expected["cell_data"]
    legacy_normal = cell_data.pop("Cp_n")
    if product == "newtsolver":
        cell_data["cp"] = legacy_normal
        return expected
    if product != "fmfsolver":
        raise ValueError(f"unknown installed-smoke product: {product!r}")

    cell_data["normal_traction_coeff"] = legacy_normal
    normals_out_stl = _record_array(golden["npz"]["arrays"]["normals_out_stl"])
    velocity_hat_stl = _record_array(golden["npz"]["arrays"]["Vhat_stl"])
    normal_dot_velocity = normals_out_stl @ velocity_hat_stl
    tangent_stl = (
        velocity_hat_stl[None, :] - normal_dot_velocity[:, None] * normals_out_stl
    )
    tangent_norm = np.linalg.norm(tangent_stl, axis=1)
    tangent_hat_stl = np.zeros_like(tangent_stl)
    defined = tangent_norm > 1.0e-12
    tangent_hat_stl[defined] = tangent_stl[defined] / tangent_norm[defined, None]
    c_face_stl = _record_array(golden["vtp"]["cell_data"]["C_face_stl"])
    area_m2 = _record_array(golden["vtp"]["cell_data"]["area_m2"])
    aref_m2 = golden["normalized_input"]["Aref_m2"]
    traction_coeff_stl = c_face_stl * (aref_m2 / area_m2)[:, None]
    tangential_traction_coeff = np.einsum(
        "ij,ij->i",
        traction_coeff_stl,
        tangent_hat_stl,
    )
    cell_data["tangential_traction_coeff"] = _float_array_record(
        tangential_traction_coeff
    )
    return expected


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", type=Path)
    parser.add_argument("--dist-dir", type=Path)
    return parser.parse_args(argv)


def _smoke_packaged_documentation() -> None:
    from panelsolver.docs_site import DocumentationSite

    with DocumentationSite() as site:
        root = site.resolve().parent
        for page in (
            "index.html",
            "search.html",
            "methods/fmf.html",
            "methods/hypersonic.html",
        ):
            if not site.resolve(page).is_file():
                raise RuntimeError(f"installed documentation page is missing: {page}")
        for name in ("LICENSE", "THIRD_PARTY_NOTICES.md", "searchindex.js"):
            if not (root / name).is_file():
                raise RuntimeError(f"installed documentation file is missing: {name}")


def _smoke_packaged_examples(staging: Path) -> None:
    from panelsolver.app import ExampleLibrary
    from panelsolver.app.sectional_definitions import read_sectional_definitions
    from panelsolver.domains import fmf, hypersonic

    library = ExampleLibrary()
    for module, domain in ((fmf, "fmf"), (hypersonic, "hypersonic")):
        for example in module.gui_spec().examples:
            destination = (
                staging
                / "packaged-examples"
                / domain
                / Path(example.input_resource).stem
            )
            input_path = library.copy_example(example, destination)
            if example.sectional_definition_resource is not None:
                read_sectional_definitions(
                    destination / example.sectional_definition_resource,
                    cp=example.sectional_kind == "cp",
                )
            frame = module.read_cases(input_path)
            if frame.empty:
                raise RuntimeError(f"installed example did not load: {input_path}")
            for raw in frame["stl_path"]:
                for raw_path in str(raw).split(";"):
                    if not Path(raw_path).is_file():
                        raise RuntimeError(
                            f"installed example geometry is missing: {raw_path}"
                        )


def _extract_release_archives(
    repository: Path,
    dist_dir: Path,
    staging: Path,
) -> Path:
    with (repository / "pyproject.toml").open("rb") as stream:
        version = str(tomllib.load(stream)["project"]["version"])
    docs_zip = dist_dir / f"panelsolver-docs-v{version}.zip"
    examples_zip = dist_dir / f"panelsolver-examples-v{version}.zip"
    destinations = (staging / "offline-docs", staging / "release-examples")
    for archive_path, destination in zip(
        (docs_zip, examples_zip), destinations, strict=True
    ):
        with zipfile.ZipFile(archive_path) as archive:
            for name in archive.namelist():
                member = Path(name)
                if member.is_absolute() or ".." in member.parts or "\\" in name:
                    raise RuntimeError(f"unsafe release archive member: {name}")
            archive.extractall(destination)
    if not (destinations[0] / "index.html").is_file():
        raise RuntimeError("docs ZIP does not extract with index.html at its root")
    return destinations[1]


def _smoke_release_examples(
    examples_root: Path,
    staging: Path,
    environment: dict[str, str],
) -> None:
    cases = (
        ("fmf", "basic.csv"),
        ("fmf", "sphere_cone.csv"),
        ("fmf", "flow_modes.csv"),
        ("fmf", "attitude_modes.csv"),
        ("fmf", "shielding.csv"),
        ("hypersonic", "basic.csv"),
        ("hypersonic", "sphere_cone.csv"),
        ("hypersonic", "pressure_models.csv"),
        ("hypersonic", "attitude_modes.csv"),
        ("hypersonic", "shielding.csv"),
    )
    command = _command_path("panelsolver")
    results = staging / "release-example-results"
    results.mkdir()
    for domain, filename in cases:
        result = subprocess.run(
            [
                command,
                domain,
                "--input",
                examples_root / "examples" / domain / filename,
                "--output",
                results / f"{domain}-{Path(filename).stem}.csv",
                "--workers",
                "1",
                "--checkpoint-every-cases",
                "0",
            ],
            cwd=examples_root,
            capture_output=True,
            text=True,
            check=False,
            env=environment,
        )
        if result.returncode != 0:
            raise RuntimeError(
                f"release example failed: {domain}/{filename}\n"
                f"stdout={result.stdout!r}\nstderr={result.stderr!r}"
            )


def _cli_input_for_available_backends(
    source: Path,
    *,
    product: str,
) -> tuple[Path, set[str]]:
    runtime = importlib.import_module("panelsolver.app.runtime")
    if runtime.trimesh_ray.has_embree:
        return source, set()
    with source.open(encoding=CSV_ENCODING, newline="") as stream:
        reader = csv.DictReader(stream)
        rows = list(reader)
        fieldnames = list(reader.fieldnames or ())
    excluded = {
        str(row.get("case_id", ""))
        for row in rows
        if str(row.get("ray_backend", "")).strip().casefold() == "embree"
    }
    selected = [row for row in rows if str(row.get("case_id", "")) not in excluded]
    filtered = source.with_name(f"{product}_installed_supported.csv")
    with filtered.open("w", encoding=CSV_ENCODING, newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(selected)
    return filtered, excluded


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    repository = args.repository.resolve()
    dist_dir = args.dist_dir.resolve() if args.dist_dir is not None else None
    contracts = repository / "tests" / "fixtures" / "phase1" / "golden"
    installed_version = importlib.metadata.version("panelsolver")
    distribution = importlib.metadata.distribution("panelsolver")
    installed = {
        entry.name: entry.value
        for entry in distribution.entry_points
        if entry.group == "console_scripts"
    }
    if installed != EXPECTED_ENTRY_POINTS:
        raise RuntimeError(f"Unexpected console scripts: {installed}")
    packaged_files = {
        str(path).replace("\\", "/") for path in (distribution.files or ())
    }
    for removed_package in ("fmfsolver", "newtsolver"):
        if importlib.util.find_spec(removed_package) is not None:
            raise RuntimeError(f"removed package remains importable: {removed_package}")
        if any(
            path == removed_package or path.startswith(f"{removed_package}/")
            for path in packaged_files
        ):
            raise RuntimeError(f"removed package remains in wheel: {removed_package}")
    if importlib.util.find_spec("panelsolver._compat") is not None:
        raise RuntimeError("removed panelsolver._compat package remains importable")

    requirements = distribution.requires or ()
    if any("xlrd" in requirement.casefold() for requirement in requirements):
        raise RuntimeError("installed wheel still requires removed xlrd dependency")
    if any(
        requirement.casefold().startswith(
            (
                "sphinx",
                "myst-parser",
                "pygments",
                "latex2mathml",
                "pydata-sphinx-theme",
                "accessible-pygments",
            )
        )
        for requirement in requirements
    ):
        raise RuntimeError("documentation build dependency leaked into runtime")

    contract_data = {
        product: json.loads(
            (contracts / product / "contracts.json").read_text(encoding="utf-8")
        )
        for product in ("fmfsolver", "newtsolver")
    }
    comparator = _load_phase1_comparator(repository)
    manifest = json.loads(
        (repository / "tests" / "fixtures" / "phase1" / "manifest.json").read_text(
            encoding="utf-8"
        )
    )
    with tempfile.TemporaryDirectory() as temp_dir:
        staging = Path(temp_dir)
        subprocess_environment = _smoke_subprocess_environment(staging)
        os.environ.clear()
        os.environ.update(subprocess_environment)
        inputs = staging / "inputs"
        shutil.copytree(
            repository / "tests" / "fixtures" / "phase1" / "inputs",
            inputs,
        )
        _prepare_current_inputs(inputs)
        excel_inputs = _prepare_current_excel_inputs(inputs)
        _smoke_high_level_api(staging, inputs)
        _smoke_sectional_cli(staging, inputs, subprocess_environment)
        _smoke_packaged_documentation()
        _smoke_packaged_examples(staging)
        _smoke_gui_entrypoint(staging)
        if dist_dir is not None:
            release_examples = _extract_release_archives(repository, dist_dir, staging)
            _smoke_release_examples(release_examples, staging, subprocess_environment)
        panel_solver = _command_path("panelsolver")
        panel_solver_gui = _command_path("panelsolver-gui")
        for arguments in (("--help",), ("fmf", "--help"), ("hypersonic", "--help")):
            gui_help = subprocess.run(
                [panel_solver_gui, *arguments],
                cwd=staging,
                capture_output=True,
                text=True,
                check=False,
                env=subprocess_environment,
            )
            if gui_help.returncode != 0 or "panelsolver-gui" not in gui_help.stdout:
                raise RuntimeError(
                    f"Panel Solver GUI help failed for {arguments!r}:\n"
                    f"stdout={gui_help.stdout!r}\nstderr={gui_help.stderr!r}"
                )
        panel_solver_help = subprocess.run(
            [panel_solver, "--help"],
            cwd=staging,
            capture_output=True,
            text=True,
            check=False,
            env=subprocess_environment,
        )
        panel_solver_help_required = (
            "Run Panel Solver for an FMF or Hypersonic flow domain.",
            "{fmf,hypersonic}",
        )
        if (
            panel_solver_help.returncode != 0
            or "usage: panelsolver" not in panel_solver_help.stdout.casefold()
            or any(
                fragment not in panel_solver_help.stdout
                for fragment in panel_solver_help_required
            )
        ):
            raise RuntimeError(
                "Panel Solver help failed:\n"
                f"stdout={panel_solver_help.stdout!r}\n"
                f"stderr={panel_solver_help.stderr!r}"
            )
        domain_cases = {
            "fmf": (
                "fmfsolver",
                "fmf_zero_plate",
                "Run the Sentman free-molecular-flow model from CSV/XLSX/XLSM input.",
                fmf,
            ),
            "hypersonic": (
                "newtsolver",
                "newt_zero_newtonian",
                "Run hypersonic panel models from CSV/XLSX/XLSM input.",
                hypersonic,
            ),
        }
        for domain, (
            product,
            case_id,
            description,
            domain_module,
        ) in domain_cases.items():
            domain_help = subprocess.run(
                [panel_solver, domain, "--help"],
                cwd=staging,
                capture_output=True,
                text=True,
                check=False,
                env=subprocess_environment,
            )
            if (
                domain_help.returncode != 0
                or f"usage: panelsolver {domain}" not in domain_help.stdout.casefold()
                or description not in domain_help.stdout
                or "Input cases file (.csv/.xlsx/.xlsm)" not in domain_help.stdout
                or "--cases CASES [CASES ...]" not in domain_help.stdout
                or "--checkpoint-every-cases" not in domain_help.stdout
                or "--verbose" not in domain_help.stdout
                or "--plain" not in domain_help.stdout
                or "--debug" not in domain_help.stdout
            ):
                raise RuntimeError(
                    f"Panel Solver {domain} help failed:\n"
                    f"stdout={domain_help.stdout!r}\nstderr={domain_help.stderr!r}"
                )
            output = staging / f"panel_solver_{domain}_results.csv"
            domain_run = subprocess.run(
                [
                    panel_solver,
                    domain,
                    "--input",
                    inputs / f"{product}_cases.csv",
                    "--output",
                    output,
                    "--cases",
                    case_id,
                    "--workers",
                    "1",
                    "--checkpoint-every-cases",
                    "0",
                ],
                cwd=staging,
                capture_output=True,
                text=True,
                check=False,
                env=subprocess_environment,
            )
            if domain_run.returncode != 0 or not output.is_file():
                raise RuntimeError(
                    f"Panel Solver {domain} run failed:\n"
                    f"stdout={domain_run.stdout!r}\n"
                    f"stderr={domain_run.stderr!r}"
                )
            header = output.read_text(encoding=CSV_ENCODING).splitlines()[0]
            if "npz" in header.casefold():
                raise RuntimeError(f"Panel Solver {domain} restored NPZ output")
            with output.open(encoding=CSV_ENCODING, newline="") as stream:
                domain_rows = list(csv.DictReader(stream))
            domain_versions = {row["solver_version"] for row in domain_rows}
            if domain_versions != {installed_version}:
                raise RuntimeError(
                    f"Panel Solver {domain} artifact version changed: "
                    f"{domain_versions!r}"
                )
            domain_total = next(row for row in domain_rows if row["scope"] == "total")
            domain_vtp = pv.read(domain_total["vtp_path"])
            if str(domain_vtp.field_data["solver_version"][0]) != installed_version:
                raise RuntimeError(f"Panel Solver {domain} CSV/VTP versions differ")
            current_frame = domain_module.read_cases(inputs / f"{product}_cases.csv")
            current_row = (
                current_frame.loc[current_frame["case_id"] == case_id].iloc[0].to_dict()
            )
            if not match_artifact_case(
                domain_vtp,
                current_row,
                domain_module.build_case_signature(current_row),
            ).matched:
                raise RuntimeError(
                    f"Panel Solver {domain} VTP did not match its current signature"
                )
            for suffix, input_path in excel_inputs[product].items():
                format_output = (
                    staging / "panel-solver-format-smoke" / domain / f"{suffix[1:]}.csv"
                )
                format_output.parent.mkdir(parents=True, exist_ok=True)
                format_run = subprocess.run(
                    [
                        panel_solver,
                        domain,
                        "--input",
                        input_path,
                        "--output",
                        format_output,
                        "--workers",
                        "1",
                        "--checkpoint-every-cases",
                        "0",
                    ],
                    cwd=staging,
                    capture_output=True,
                    text=True,
                    check=False,
                    env=subprocess_environment,
                )
                if format_run.returncode != 0 or not format_output.is_file():
                    raise RuntimeError(
                        f"Panel Solver {domain} {suffix} run failed:\n"
                        f"stdout={format_run.stdout!r}\n"
                        f"stderr={format_run.stderr!r}"
                    )
        historical_groups = {"fmfsolver": "fmf", "newtsolver": "hypersonic"}
        for product, domain in historical_groups.items():
            cli_input, excluded_cases = _cli_input_for_available_backends(
                inputs / f"{product}_cases.csv",
                product=product,
            )
            empty_cases = subprocess.run(
                [panel_solver, domain, "--input", "cases.csv", "--cases"],
                cwd=staging,
                capture_output=True,
                text=True,
                check=False,
                env=subprocess_environment,
            )
            if empty_cases.returncode != 2 or "expected at least one argument" not in (
                empty_cases.stderr
            ):
                raise RuntimeError(
                    f"{product} explicit empty --cases did not fail in argparse: "
                    f"{empty_cases.returncode}\nstdout={empty_cases.stdout!r}\n"
                    f"stderr={empty_cases.stderr!r}"
                )

            output = staging / f"{product}_results.csv"
            run_result = subprocess.run(
                [
                    panel_solver,
                    domain,
                    "--input",
                    cli_input,
                    "--output",
                    output,
                    "--workers",
                    "1",
                    "--checkpoint-every-cases",
                    "0",
                ],
                cwd=staging,
                capture_output=True,
                text=True,
                check=False,
                env=subprocess_environment,
            )
            if run_result.returncode != 0:
                raise RuntimeError(
                    f"{product} sample failed:\n{run_result.stdout}\n{run_result.stderr}"
                )
            with output.open(encoding=CSV_ENCODING, newline="") as stream:
                reader = csv.DictReader(stream)
                rows = list(reader)
                columns = list(reader.fieldnames or ())
            contract = contract_data[product]["cli_run"]
            expected_columns = _current_expected_columns(contract["result_csv_columns"])
            if columns != expected_columns:
                raise RuntimeError(f"{product} result columns changed")
            if "save_npz_on" in columns or "npz_path" in columns:
                raise RuntimeError(f"{product} summary retains removed NPZ columns")
            if "out_dir" in columns:
                raise RuntimeError(f"{product} summary retains removed out_dir column")
            current_versions = {row["solver_version"] for row in rows}
            if current_versions != {installed_version}:
                raise RuntimeError(
                    f"{product} artifact version changed: {current_versions!r}"
                )
            case_order = [row["case_id"] for row in rows if row["scope"] == "total"]
            expected_case_order = [
                case_id
                for case_id in contract["case_order"]
                if case_id not in excluded_cases
            ]
            if case_order != expected_case_order:
                raise RuntimeError(f"{product} case order changed: {case_order}")
            semantic_csv = comparator._read_semantic_csv(
                output,
                roots={inputs.resolve(): "<fixture-root>"},
            )
            for case_id in case_order:
                vtp_path = inputs / "outputs" / f"{case_id}.vtp"
                if not vtp_path.is_file():
                    raise RuntimeError(f"{product} did not write VTP for {case_id}")
                golden = json.loads(
                    (contracts / product / f"{case_id}.json").read_text(
                        encoding="utf-8"
                    )
                )
                expected = {
                    "csv": {
                        "columns": expected_columns,
                        "rows": _current_expected_csv_rows(golden),
                    },
                    "vtp": _current_expected_vtp(product, golden),
                }
                for expected_row in expected["csv"]["rows"]:
                    expected_row["solver_version"] = installed_version
                expected["vtp"]["field_data"]["solver_version"]["values"] = [
                    installed_version
                ]
                actual = {
                    "csv": {
                        "columns": semantic_csv["columns"],
                        "rows": [
                            row
                            for row in semantic_csv["rows"]
                            if row["case_id"] == case_id
                        ],
                    },
                    "vtp": comparator._read_vtp(
                        vtp_path,
                        roots={inputs.resolve(): "<fixture-root>"},
                    ),
                }
                actual_csv_versions = {
                    row["solver_version"] for row in actual["csv"]["rows"]
                }
                actual_vtp_version = actual["vtp"]["field_data"]["solver_version"][
                    "values"
                ][0]
                if (
                    actual_csv_versions != {installed_version}
                    or actual_vtp_version != installed_version
                ):
                    raise RuntimeError(
                        f"{product} CSV/VTP distribution versions differ for {case_id}"
                    )
                differences = comparator._compare_values(
                    expected,
                    actual,
                    manifest=manifest,
                    profile_name=golden["provenance"]["tolerance_profile"],
                )
                if differences:
                    raise RuntimeError(
                        f"{product} installed semantics differ for {case_id}: "
                        f"{differences[:5]}"
                    )
            if list(inputs.rglob("*.npz")):
                raise RuntimeError(f"{product} unexpectedly wrote NPZ output")

            rejected_output = staging / "format-smoke" / product / "xls.csv"
            rejected_output.parent.mkdir(parents=True, exist_ok=True)
            rejected = subprocess.run(
                [
                    panel_solver,
                    domain,
                    "--input",
                    inputs / f"{product}_cases.xls",
                    "--output",
                    rejected_output,
                ],
                cwd=staging,
                capture_output=True,
                text=True,
                check=False,
                env=subprocess_environment,
            )
            rejection_text = f"{rejected.stdout}\n{rejected.stderr}"
            if (
                rejected.returncode == 0
                or rejected_output.exists()
                or "Legacy .xls input is no longer supported" not in rejection_text
                or ".xlsx" not in rejection_text
                or ".csv" not in rejection_text
            ):
                raise RuntimeError(
                    f"{product} legacy .xls migration rejection changed:\n"
                    f"{rejection_text}"
                )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
