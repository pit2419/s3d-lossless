# S3D

**S3D is a bit-exact lossless compressor for 3-D scientific and medical
numerical arrays.** It is designed for typed volumes such as CT/MRI data,
microscopy stacks, simulation grids, and other `(z, x, y)` numeric arrays.

**Scope:** S3D is optimized for typed 3-D numerical arrays, not for general
unstructured files. It can technically operate on arbitrary bytes if you map
them to a 3-D byte array, but for text, images, video, or already-compressed
media it is generally not competitive with dedicated tools. Those formats
often already contain entropy-coded data, so further lossless compression
gives little or no gain.

Project page: <https://pit2419.github.io/s3d-lossless/>  
Benchmarks: [`BENCHMARKS.md`](BENCHMARKS.md)  
Release: <https://github.com/pit2419/s3d-lossless/releases/tag/v1.0.0-beta.4>  
Release notes: [`RELEASE_NOTES_v1.0.0-beta.4.md`](RELEASE_NOTES_v1.0.0-beta.4.md)

**Which profile?** Use `fast` for speed, `archive` for the recommended
archive setting, `balanced` for a small extra ratio, and `archive_max` only
when maximum compression matters more than time.

## In plain terms

S3D takes a typed 3-D array, rearranges its bytes or bits so that similar
values sit closer together, and then runs a standard lossless codec on the
result. It stores the dtype, shape, transform, codec and checksum, so the
decoder can reconstruct the original array byte-for-byte. The underlying
codecs are mature tools; S3D's contribution is the 3-D-aware reversible
preprocessing and the profile/selection policy around them.

## What it does

- Stores a versioned S3D V1 header with dtype, shape, transform, codec and
  CRC-32.
- Supports reversible transforms: no filter, Byte Shuffle, Bitshuffle,
  3-D Lorenzo prediction and sparse coordinate coding.
- Provides four speed/ratio profiles:
  - `fast`: native Blosc2 shuffle + Zstd, speed-priority;
  - `balanced`: native Blosc2 shuffle/bitshuffle candidates;
  - `archive`: 7-Zip multithreaded LZMA2 + cheap transform selection
    (bounded z-layer sampling for large volumes);
  - `archive_max`: Top-2 transform candidates + 7-Zip multithreaded LZMA2
    preset 9, ranked on a bounded sample; the older Python-LZMA Top-K path
    remains available as `archive_max_legacy`.
- Preserves integer and IEEE-754 bit patterns, including signed zero, NaN
  payloads, and infinities.
- Includes an independent decoder, chunked streaming with resume, HDF5/Zarr
  adapters, and a native HDF5 filter plugin source.

### Automotive and LiDAR data

Automotive LiDAR point-cloud data is handled by the separate `lidar_engine`
in the full research repository, not by S3D. S3D can potentially compress
automotive data that is already a typed 3-D array (for example an organized
range image or a 3-D sensor tensor), but this use has not been benchmarked
here. Do not treat it as a proven automotive point-cloud format.

## Quick start (from git)

```bash
git clone https://github.com/pit2419/s3d-lossless.git
cd s3d-lossless
python -m pip install -r requirements.txt
python examples/quickstart.py
python -m unittest discover -s tests -p "test_*.py"
```

Once PyPI publication is enabled, installation is simply:

```bash
python -m pip install s3d-lossless
```

You can also install the wheel attached to the GitHub Release until then.

For a local editable install:

```bash
python -m pip install -e .
```

Basic API:

```python
import numpy as np
import s3d

# Memory order for S3D is (nz, nx, ny); the API derives shape=(nx, ny, nz).
arr = np.arange(16 * 16 * 16, dtype=np.float32).reshape(16, 16, 16)

blob = s3d.compress(arr, mode="fast")
raw = s3d.decompress(blob)
assert raw == arr.tobytes()
```

For raw bytes, pass `dtype` and `shape=(nx, ny, nz)` explicitly:

```python
blob = s3d.compress(raw_bytes, dtype="float32", shape=(16, 16, 16), mode="balanced")
```

## Profiles

Measured on 9 real volumes, 113,016,832 bytes total:

| Profile | Output | Encode time | Decode time | Notes |
|---|---:|---:|---:|---|
| fast | 42,223,173 B | 0.88 s | 0.23 s | native Blosc2 shuffle+Zstd |
| balanced | 42,160,403 B | 1.30 s | 0.21 s | native shuffle/bitshuffle |
| archive | 37,180,580 B | 25.43 s | 2.20 s | 7-Zip LZMA2 preset 5, sampled ranking |
| archive_max | 36,941,159 B | 41.77 s | 2.15 s | Top-2 candidates + 7-Zip LZMA2 preset 9 |

The table uses one warm-up pass followed by five timed runs and reports the
median of the total encode/decode times. `archive_max` now uses the same
multithreaded 7-Zip LZMA2 backend as `archive`, but evaluates two ranked
transform candidates at preset 9. The old Python-LZMA Top-K path is still
available as `archive_max_legacy` for maximum-ratio experiments; it is much
slower and was measured at 36,431,932 B / 163.99 s before the native path was
added.

The timings above depend on data and hardware. See
[`reports/s3d_profiles_median5_report.json`](reports/s3d_profiles_median5_report.json).
`archive` needs a `7zr` executable; install 7-Zip or place `7zr.exe` under
`tools/`. Without it, the archive profile falls back to the slower built-in
LZMA path.

## Format and independent decoder

The frozen on-disk format is specified in
[`S3D_FORMAT_V1.md`](S3D_FORMAT_V1.md). The independent decoder
[`s3d_independent.py`](s3d_independent.py) does not import the encoder and
supports both the single-volume S3D V1 container and the `S3S1` chunked stream.

## HDF5, Zarr and streaming

- [`hdf5_s3d.py`](hdf5_s3d.py): application-level HDF5 chunk backend.
- [`hdf5_s3d_filter.c`](hdf5_s3d_filter.c): native HDF5 filter plugin source
  (filter ID `32001`, fast/balanced Blosc2 path); a prebuilt Windows DLL is
  in `tools/hdf5_plugin/`; build instructions are in
  [`HDF5_FILTER.md`](HDF5_FILTER.md).
- [`s3d_zarr_codec.py`](s3d_zarr_codec.py): numcodecs/Zarr v2 codec.
- [`structured_stream.py`](structured_stream.py): z-chunked streaming
  container with `.part` resume, configurable checkpoint flushing
  (`--flush-every`, default 4 chunks) and optional `--fsync`.

The native HDF5 plugin currently covers fast/balanced; archive and
archive_max remain available through the application-level HDF5 wrapper.

## Validation and tests

The repository includes:

- format/API tests;
- independent decoder tests for every transform and codec family;
- HDF5/Zarr integration tests;
- streaming/resume and corruption tests;
- held-out validation and ablation results under `reports/`.

Reproduce the nine-volume benchmark:

```bash
python scripts/download_benchmark_data.py
python scripts/reproduce_benchmark.py
```

The full development repository also contains AT3D and LiDAR experiments:
<https://github.com/pit2419/at3d-s3d-lidar>.

## Status and limitations

S3D is a research/engineering Beta, not a finished commercial product.
The native HDF5 plugin supports only fast/balanced; cross-platform CI needs to
be run on Linux and macOS; and independent validation on larger unseen
datasets is still needed.

## License

Apache-2.0. Third-party components (Blosc2, Zstandard, 7-Zip/LZMA, HDF5, Zarr,
etc.) remain under their respective licenses.
