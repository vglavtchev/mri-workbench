"""Lightweight orthogonal slice viewer (no napari / Qt)."""

from __future__ import annotations

import numpy as np
from matplotlib import pyplot as plt

from mri_workbench.io import VolumeData


def show_volume_mpl(primary: VolumeData, overlay: VolumeData | None = None) -> None:
    vol = primary.array
    z, y, x = (np.array(vol.shape) // 2).astype(int)
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    fig.suptitle("MRI Workbench (matplotlib) — axial | coronal | sagittal")

    def _show(ax, img2d: np.ndarray, title: str) -> None:
        ax.imshow(img2d.T, cmap="gray", origin="lower", aspect="equal")
        ax.set_title(title)
        ax.axis("off")

    _show(axes[0], vol[z, :, :], f"Axial z={z}")
    _show(axes[1], vol[:, y, :], f"Coronal y={y}")
    _show(axes[2], vol[:, :, x], f"Sagittal x={x}")

    if overlay is not None:
        # Optional red tint where overlay > 0 on middle slices
        o = overlay.array
        for ax, slc in zip(
            axes,
            (o[z, :, :], o[:, y, :], o[:, :, x]),
            strict=True,
        ):
            mask = slc.T > 0
            rgba = np.zeros((*mask.shape, 4), dtype=np.float32)
            rgba[mask, 0] = 1.0
            rgba[mask, 3] = 0.35
            ax.imshow(rgba, origin="lower", aspect="equal")

    plt.tight_layout()
    plt.show()
