# S3D v1.0.0-beta.1

First public beta of S3D, a bit-exact lossless compressor for 3-D scientific
and medical numerical arrays.

## Highlights

- Frozen S3D V1 single-volume format with CRC-32 and independent decoder.
- Four profiles: `fast`, `balanced`, `archive`, `archive_max`.
- Bit-exact float32/float64 preservation, including signed zero and NaN
  payloads.
- `S3S1` chunked streaming container with `.part` resume support.
- HDF5 application-level wrapper and Zarr/numcodecs codec.
- Native HDF5 filter plugin source for fast/balanced Blosc2 chunks
  (filter ID 32001; build artifact not committed).
- Public API: `s3d.compress(data, dtype, shape, mode=...)` and
  `s3d.decompress(blob)`.
- First benchmark snapshot on nine real 3-D volumes (113,016,832 bytes).

## Benchmark summary

| Profile | Output | Encode time | Decode time |
|---|---:|---:|---:|
| fast | 42,223,173 B | 0.858 s | 0.217 s |
| balanced | 42,160,403 B | 1.327 s | 0.212 s |
| archive (preset 5) | 37,180,580 B | 30.092 s | 2.391 s |
| archive_max | 36,431,932 B | 163.995 s | 1.907 s |

See `BENCHMARKS.md` and `reports/` for methodology and context. The fast
profile is intentionally close to native Blosc2; archive paths provide the
larger ratio gains.

## Compatibility

- Python 3.10+.
- Core: NumPy, Zstandard, Blosc2; optional Numba, h5py, Zarr, numcodecs.
- `archive` needs a `7zr` executable; without it S3D falls back to the slower
  built-in LZMA path.
- Windows x86-64 is the currently tested environment; Linux/macOS CI is
  configured but needs to be run.

## Known limitations

- Native HDF5 plugin covers fast/balanced only.
- `archive` and `archive_max` are not intended for real-time workloads.
- Validation on larger, unseen, multi-institution datasets is still pending.
- No patent application is planned for this release; this is an open-source
  research/engineering Beta.

## License

Apache-2.0. Third-party components remain under their respective licenses.
