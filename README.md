# MRI Workbench

Read MRI volumes (DICOM series or NIfTI), open them in **napari** for interactive 3D visualization, and plug in **PyTorch / MONAI** models for analysis.

## Why these tools

| Layer | Tool | Role |
|--------|------|------|
| I/O | **pydicom** + **SimpleITK** | DICOM folders, tags, spatial consistency, resampling |
| I/O | **nibabel** | NIfTI / Analyze common in research pipelines |
| View | **napari** | Fast GPU-backed slices, overlays (segmentations, heatmaps), plugins |
| ML | **MONAI** on **PyTorch** | Transforms, networks, metrics aligned with medical imaging |

For clinical PACS workflows or web viewers, consider **OHIF** / **cornerstone3D** later; this repo starts with a strong local research stack.

## Setup

**Core** (I/O + matplotlib slice viewer — small install):

```bash
cd ~/dev/mri-workbench
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

**Interactive 3D** (napari + Qt; large download):

```bash
pip install -e ".[viz]"
```

**ML** (PyTorch + MONAI):

```bash
pip install -e ".[ml]"
```

Or everything: `pip install -e ".[all]"` (needs several GB free disk).

GPU PyTorch: follow [pytorch.org](https://pytorch.org) for your CUDA version when installing the `ml` extra.

## Usage

**NIfTI**

```bash
mri-view --nifti /path/to/volume.nii.gz
```

Force matplotlib (no napari):

```bash
mri-view --nifti /path/to/volume.nii.gz --backend matplotlib
```

**DICOM folder** (one series; files should share `SeriesInstanceUID`)

```bash
mri-view --dicom /path/to/dicom/folder
```

Optional second volume as a layer (e.g. segmentation or second modality):

```bash
mri-view --nifti T1.nii.gz --overlay seg.nii.gz
```

## Machine learning models and rationale

### What ships in this package

| Piece | Model / behavior | Rationale |
|--------|------------------|-----------|
| **Default `analysis` API** | **`run_dummy_analysis`** — intensity statistics only (`analysis.py`) | Keeps the **core install small** and free of multi-gigabyte weights. Confirms the I/O → `numpy` path works before you plug in a real network. |
| **Optional `[ml]` extra** | **PyTorch** + **MONAI** (`pip install -e ".[ml]"`) | **MONAI** is the de facto PyTorch companion for **medical imaging**: spatial transforms, sliding-window inference, losses, and reference architectures aligned with **3D volumes** and radiology conventions. **PyTorch** is the ecosystem standard for custom research models and for reusing published checkpoints. |

There is **no bundled segmentation or classification checkpoint** in this repository: you choose the architecture (e.g. U-Net, Swin UNETR) and weights according to your task, data, and compliance constraints.

### Why MONAI (when you enable `ml`)

1. **Same tensor world as research literature** — Most public **MRI** segmentation / registration examples assume **PyTorch**-style tensors and augmentations; MONAI encodes common **medical** defaults (spacing-aware resampling, patch-based 3D inference) so you spend less time reimplementing boilerplate.

2. **Composable with this repo’s volumes** — `io.py` already yields **`(Z, Y, X)` float32** arrays consistent with SimpleITK-backed loading; MONAI transforms and inferers can consume that layout directly after you add channel/batch dimensions and metadata as needed.

3. **Optional, not mandatory** — Visualization and I/O work **without** PyTorch; you only pay the disk and dependency cost when you install `.[ml]` or `.[all]`.

### Alternatives (not integrated here)

For **vision–language** narrative over slice montages (report-style text), a separate stack (e.g. local **VLM** on exported PNGs) is a different product shape than **voxel-level** inference inside `mri-workbench`. For **pure viewing** without ML, use the core or `viz` extras only.

## Analysis hook

`mri_workbench.analysis.run_dummy_analysis(volume)` returns a dict placeholder. Replace with a MONAI `Inferer` or your own `torch.nn.Module` using the same `numpy` array orientation as loaded by this package (SimpleITK LPS / numpy order documented in code comments).

## Layout

- `src/mri_workbench/io.py` — load DICOM series or NIfTI → `numpy` float32 volume + spacing
- `src/mri_workbench/viewer.py` — napari viewer + optional overlay
- `src/mri_workbench/analysis.py` — ML entry point stub
- `src/mri_workbench/cli.py` — CLI

## Cursor: auto-push after agent runs

This repo includes a **project hook** (`.cursor/hooks.json`) that runs when an **Agent** turn finishes successfully (`stop` event, status not `aborted` / `error`). It **selectively stages** paths that look like **documentation** (`*.md`, `docs/`) or **meaningful application changes** (`src/`, `tests/`, `pyproject.toml`, `.github/`, `.cursor/hooks*`, common root configs), then **`git commit`** and **`git push`** to **`origin`** if there is something to commit.

Requirements:

- Open this folder as a **trusted** Cursor **workspace root** (not only a subfolder of a larger workspace), or project hooks may not load.
- Configure **`git remote add origin …`** and credentials so **`git push`** works non-interactively where possible.
- Set **`user.name` / `user.email`** for commits.

Disable anytime: **`CURSOR_AUTO_PUSH=0`** (or `false` / `no` / `off`) in the environment Cursor inherits.

Logs go to the **Hooks** output channel (`[auto_push]` on stderr).

## Repository policy (no imaging data in git)

This repository is intended to hold **source code and documentation only**. Do not commit raw **DICOM**, **NIfTI**, other volume formats, or **raster exports** (PNG/JPEG/TIFF montages, X-ray plates, and similar). The `.gitignore` lists common extensions and data folders; keep all patient or study files outside the tree (local paths, separate encrypted storage, or a private data volume). If you ever need a small non-clinical asset under version control, add it with an explicit `git add -f <path>` after team review.

## Disclaimer

Not a medical device. For research and engineering only; validate any model on your data and regulatory context.
