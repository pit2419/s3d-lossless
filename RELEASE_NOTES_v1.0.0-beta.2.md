# S3D v1.0.0-beta.2

This release adds the prebuilt Windows x86-64 HDF5 filter plugin and keeps
the S3D V1 core API unchanged.

## Added

- `tools/hdf5_plugin/s3d_hdf5_filter.dll` — native HDF5 filter for the
  fast/balanced Blosc2 path (filter ID 32001).
- DLL SHA-256:
  `112a5945e63001f0d8a9bbef0e587ad3f530ad2a21d330fd57078563ca3a43a4`

## Notes

- The Windows DLL requires `h5py` and `blosc2` Python packages; the helper
  `hdf5_filter.py` adds the needed DLL directories.
- The native plugin covers fast/balanced only. Archive and archive_max remain
  available through the application-level HDF5 wrapper.
- Linux/macOS plugin builds still need to be produced on those platforms.

See `RELEASE_NOTES_v1.0.0-beta.1.md` for the initial beta feature list.
