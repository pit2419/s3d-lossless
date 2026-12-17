# S3D v1.0.0-beta.3

This release packages S3D as a Python distribution and makes the benchmark
data pipeline reproducible.

## Added

- Python wheel and source distribution attached to the GitHub Release:
  - `s3d_lossless-1.0.0b3-py3-none-any.whl`
  - `s3d_lossless-1.0.0b3.tar.gz`
- `scripts/download_benchmark_data.py` for the public scikit-image and
  OpenMind volumes.
- `scripts/reproduce_benchmark.py` for the nine-volume profile benchmark.
- `GITHUB_SETUP.md` updated with PyPI publishing notes and remaining
  repository settings.

## Core behavior

The S3D V1 format and public API are unchanged from beta.2. Existing files
and API calls remain compatible. The Windows HDF5 filter DLL is still
attached to the release.

## Installation

After PyPI publication:

```bash
python -m pip install s3d-lossless
```

Until PyPI publication, install the release wheel or install from git:

```bash
python -m pip install https://github.com/pit2419/s3d-lossless/releases/download/v1.0.0-beta.3/s3d_lossless-1.0.0b3-py3-none-any.whl
```
