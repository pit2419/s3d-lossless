# Prebuilt HDF5 S3D filter (Windows x86-64)

`s3d_hdf5_filter.dll` implements the S3D fast/balanced Blosc2 chunk filter
for HDF5, filter ID `32001`.

Requirements:

- Windows x86-64;
- Python packages `h5py` and `blosc2` (the `blosc2` package supplies
  `libblosc2.dll`).

Use the included helper:

```python
import hdf5_filter

hdf5_filter.register_plugin()
```

The helper finds this DLL relative to the repository root and registers it
with the current h5py process. Build instructions for other platforms are in
`HDF5_FILTER.md` at the repository root.

SHA-256:

```text
112a5945e63001f0d8a9bbef0e587ad3f530ad2a21d330fd57078563ca3a43a4
```
