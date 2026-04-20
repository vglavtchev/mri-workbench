"""Volume I/O: DICOM series and NIfTI → numpy (z, y, x) + voxel spacing (sz, sy, sx)."""

from __future__ import annotations

from pathlib import Path
from typing import NamedTuple

import nibabel as nib
import numpy as np
import SimpleITK as sitk


class VolumeData(NamedTuple):
    """Image volume aligned for napari (axis order z, y, x)."""

    array: np.ndarray  # float32, shape (Z, Y, X)
    spacing_mm: tuple[float, float, float]  # (sz, sy, sx)
    source: str


def load_nifti(path: str | Path) -> VolumeData:
    path = Path(path)
    img = nib.load(str(path))
    data = np.asarray(img.get_fdata(), dtype=np.float32)
    # nibabel typically gives (x, y, z); napari expects (z, y, x)
    if data.ndim != 3:
        raise ValueError(f"Expected 3D NIfTI, got shape {data.shape}")
    data = np.transpose(data, (2, 1, 0))
    zooms = img.header.get_zooms()[:3]
    spacing = (float(zooms[2]), float(zooms[1]), float(zooms[0]))
    return VolumeData(array=data, spacing_mm=spacing, source=str(path.resolve()))


def load_dicom_series(
    folder: str | Path,
    *,
    series_index: int = 0,
    series_uid: str | None = None,
) -> VolumeData:
    folder = Path(folder)
    if not folder.is_dir():
        raise NotADirectoryError(folder)

    reader = sitk.ImageSeriesReader()
    ids = list(reader.GetGDCMSeriesIDs(str(folder)))
    if not ids:
        raise FileNotFoundError(f"No DICOM series in {folder}")
    if series_uid is not None:
        suid = series_uid.strip()
        if suid not in ids:
            raise ValueError(
                f"SeriesInstanceUID not found under {folder}: {suid!r}. "
                f"Found {len(ids)} series; run: mri-dicom-inventory {folder}"
            )
        series = suid
    elif series_index < 0 or series_index >= len(ids):
        raise IndexError(
            f"DICOM series_index {series_index} out of range (0..{len(ids) - 1}); "
            f"run: mri-dicom-inventory {folder}"
        )
    else:
        series = ids[series_index]
    files = reader.GetGDCMSeriesFileNames(str(folder), series)
    reader.SetFileNames(files)
    itk_img = reader.Execute()
    arr = sitk.GetArrayFromImage(itk_img).astype(np.float32)
    spacing = tuple(float(x) for x in itk_img.GetSpacing()[::-1])
    return VolumeData(array=arr, spacing_mm=spacing, source=str(folder.resolve()))
