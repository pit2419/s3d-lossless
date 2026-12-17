# S3D v1.0.0-beta.4

This release packages the current S3D API with complete Python package
metadata and reproducible benchmark scripts.

## Added and fixed

- Declared runtime dependencies (`numpy`, `zstandard`, `blosc2`) and optional
  extras (`hdf5`, `accelerate`, `benchmark`, `dev`) in `pyproject.toml`.
- Wheel and source distribution attached to the release.
- `scripts/download_benchmark_data.py` and `scripts/reproduce_benchmark.py`
  for the nine-volume benchmark.
- Prebuilt Windows HDF5 plugin DLL attached to the release.
- Cross-platform HDF5 plugin build script and manual GitHub Actions workflow.
- PyPI Trusted Publishing workflow configuration.

## Install

```bash
python -m pip install s3d-lossless
```

After the PyPI project is published, this installs the core package and its
runtime dependencies. Until then, install the release wheel or use:

```bash
python -m pip install git+https://github.com/pit2419/s3d-lossless
```

The S3D V1 file format and core API are unchanged.
