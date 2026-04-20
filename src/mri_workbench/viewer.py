"""Open volumes in napari (optional) or matplotlib."""

from __future__ import annotations

from mri_workbench.io import VolumeData
from mri_workbench.viewer_matplotlib import show_volume_mpl


def show_volume(
    primary: VolumeData,
    overlay: VolumeData | None = None,
    title: str = "MRI Workbench",
    backend: str = "auto",
) -> None:
    """
    backend: 'napari' | 'matplotlib' | 'auto' (napari if installed, else matplotlib).
    """
    use = backend
    if use == "auto":
        try:
            import napari  # noqa: F401

            use = "napari"
        except ImportError:
            use = "matplotlib"
    elif use == "napari":
        try:
            import napari  # noqa: F401
        except ImportError as e:
            raise ImportError(
                "napari is not installed. Run: pip install -e \".[viz]\" "
                "or use --backend matplotlib"
            ) from e

    if use == "napari":
        _show_napari(primary, overlay, title)
    elif use == "matplotlib":
        show_volume_mpl(primary, overlay)
    else:
        raise ValueError(f"Unknown backend {use!r}; use napari, matplotlib, or auto")


def _show_napari(
    primary: VolumeData,
    overlay: VolumeData | None,
    title: str,
) -> None:
    import napari

    viewer = napari.Viewer(title=title)
    viewer.add_image(
        primary.array,
        name="volume",
        scale=primary.spacing_mm,
        colormap="gray",
        blending="translucent",
    )
    if overlay is not None:
        o = overlay.array
        if o.shape != primary.array.shape:
            raise ValueError(
                f"Overlay shape {o.shape} does not match primary {primary.array.shape}"
            )
        viewer.add_image(
            o,
            name="overlay",
            scale=overlay.spacing_mm,
            opacity=0.5,
            colormap="red",
            blending="additive",
        )
    napari.run()
