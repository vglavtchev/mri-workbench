"""List DICOM series under a folder (walk + pydicom headers; no SimpleITK)."""

from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from pathlib import Path

import pydicom


def _iter_candidate_files(root: Path):
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        # Skip obvious non-images (still try DICOMDIR below elsewhere)
        if p.name.upper() in {"DICOMDIR"}:
            yield p
            continue
        if p.suffix.lower() in {".htm", ".html", ".exe", ".dll", ".txt", ".xml", ".inf"}:
            continue
        yield p


def inventory(root: Path) -> list[dict]:
    """Return one dict per SeriesInstanceUID under root."""
    by_uid: dict[str, dict] = {}
    files_by_uid: dict[str, list[Path]] = defaultdict(list)

    for path in _iter_candidate_files(root):
        try:
            ds = pydicom.dcmread(path, stop_before_pixels=True, force=True)
        except Exception:
            continue
        if "SeriesInstanceUID" not in ds or "SOPInstanceUID" not in ds:
            continue
        uid = str(ds.SeriesInstanceUID)
        files_by_uid[uid].append(path)
        if uid not in by_uid:
            by_uid[uid] = {
                "series_uid": uid,
                "modality": str(ds.get("Modality", "")),
                "series_description": str(ds.get("SeriesDescription", "")).strip(),
                "study_date": str(ds.get("StudyDate", "")),
                "study_description": str(ds.get("StudyDescription", "")).strip(),
            }

    rows: list[dict] = []
    for uid, meta in by_uid.items():
        paths = files_by_uid[uid]
        rows.append({**meta, "n_files": len(paths), "example_path": str(min(paths, key=lambda p: str(p)))})
    rows.sort(key=lambda r: (r["study_date"], r["series_description"], r["series_uid"]))
    return rows


def main() -> None:
    p = argparse.ArgumentParser(description="List DICOM series under a directory tree")
    p.add_argument("folder", type=Path, help="Root folder to scan (e.g. .../Disc1/DICOM)")
    args = p.parse_args()
    if not args.folder.is_dir():
        print(f"Not a directory: {args.folder}", file=sys.stderr)
        sys.exit(1)
    rows = inventory(args.folder)
    if not rows:
        print("No DICOM image series found.", file=sys.stderr)
        sys.exit(2)
    for i, r in enumerate(rows):
        desc = (r["series_description"] or "(no description)")[:60]
        stdy = (r["study_description"] or "")[:40]
        print(
            f"[{i}] {r['modality']:4} n={r['n_files']:4}  {r['study_date']}  "
            f"{desc!r}  study={stdy!r}"
        )
        print(f"      uid={r['series_uid']}")
        print(f"      {r['example_path']}")


if __name__ == "__main__":  # pragma: no cover
    main()
