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

## 3. Optional prebuilt Windows HDF5 plugin asset

The DLL is not committed to the repository. To make it available without a
local build, attach the locally built file to the GitHub Release:

```text
tools/hdf5_plugin/s3d_hdf5_filter.dll
```

The plugin is currently Windows x86-64 only and covers the fast/balanced
Blosc2 path. Build instructions are in `HDF5_FILTER.md`.
