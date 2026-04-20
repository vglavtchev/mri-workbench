"""CLI: mri-view."""

from __future__ import annotations

import argparse
import json
import sys

from mri_workbench import analysis
from mri_workbench import io
from mri_workbench import viewer


def main() -> None:
    p = argparse.ArgumentParser(description="MRI Workbench — visualize and analyze MRI volumes")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--nifti", type=str, help="Path to .nii or .nii.gz")
    g.add_argument(
        "--dicom",
        type=str,
        help="Folder scanned for DICOM (entire study tree or one SE... folder)",
    )
    p.add_argument(
        "--dicom-series-index",
        type=int,
        default=0,
        metavar="N",
        help="Which series to load (SimpleITK order; prefer --dicom-series-uid when unsure)",
    )
    p.add_argument(
        "--dicom-series-uid",
        type=str,
        default=None,
        metavar="UID",
        help="SeriesInstanceUID to load (from mri-dicom-inventory); overrides --dicom-series-index",
    )
    p.add_argument("--overlay", type=str, default=None, help="Optional NIfTI overlay path")
    p.add_argument(
        "--analyze",
        action="store_true",
        help="Run analysis stub and print JSON before opening viewer",
    )
    p.add_argument(
        "--backend",
        choices=("auto", "napari", "matplotlib"),
        default="auto",
        help="Viewer: napari (install .[viz]), matplotlib (always available), or auto",
    )
    args = p.parse_args()

    if args.nifti:
        primary = io.load_nifti(args.nifti)
    else:
        primary = io.load_dicom_series(
            args.dicom,
            series_index=args.dicom_series_index,
            series_uid=args.dicom_series_uid,
        )

    overlay = io.load_nifti(args.overlay) if args.overlay else None

    if args.analyze:
        report = analysis.run_dummy_analysis(primary.array)
        report["source"] = primary.source
        json.dump(report, sys.stdout, indent=2)
        print()

    viewer.show_volume(primary, overlay, backend=args.backend)
