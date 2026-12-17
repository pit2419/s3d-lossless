# GitHub repository settings

These are the remaining one-time settings that cannot be applied with a
normal `git push`.

## 1. Enable the project page

Repository → **Settings** → **Pages**

```text
Build and deployment
Source: Deploy from a branch
Branch: main
Folder: /docs
```

The page source is already in `docs/index.html`; `.nojekyll` is committed.
Expected URL:

<https://pit2419.github.io/s3d-lossless/>

## 2. Fill About, description and topics

On the repository home page, click the gear next to **About**.

**Description**

```text
Bit-exact lossless compression for 3D scientific and medical arrays — S3D V1, HDF5/Zarr, four profiles.
```

**Website**

```text
https://pit2419.github.io/s3d-lossless/
```

**Topics**

```text
compression
lossless-compression
scientific-data
hdf5
zarr
numpy
3d
blosc2
lidar
```

For `at3d-s3d-lidar`:

**Description**

```text
AT3D/S3D/LiDAR lossless compression research suite: 3D numeric arrays, general files, and point clouds.
```

**Topics**

```text
compression
lossless-compression
scientific-data
hdf5
zarr
numpy
3d
blosc2
lidar
```

## 3. Prebuilt Windows HDF5 plugin

The Windows x86-64 DLL is committed at
`tools/hdf5_plugin/s3d_hdf5_filter.dll` and is attached to the release
assets by the release workflow. It covers the fast/balanced Blosc2 path;
build instructions are in `HDF5_FILTER.md`.

## 4. PyPI publication (optional but recommended)

The package name `s3d-lossless` is configured in `pyproject.toml`. The
repository contains a manual `publish-pypi.yml` workflow using PyPI Trusted
Publishing.

On PyPI:

1. Create/claim the project `s3d-lossless`.
2. Add a GitHub Trusted Publisher with:
   - owner: `pit2419`
   - repository: `s3d-lossless`
   - workflow: `publish-pypi.yml`
   - environment: `pypi`
3. On GitHub, open **Actions → publish-pypi → Run workflow**.

The workflow builds a wheel and source distribution and uploads them with
`pypa/gh-action-pypi-publish`. Until you run it, users can install the wheel
from the GitHub Release or with `pip install git+https://github.com/pit2419/s3d-lossless`.
