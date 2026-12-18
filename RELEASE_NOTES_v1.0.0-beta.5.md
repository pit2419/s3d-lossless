# S3D v1.0.0-beta.5

This release collects the S3D performance and streaming improvements made
after beta.4. The S3D V1 file format and public API remain compatible.

## Performance

- fast/balanced no longer copy the entire volume before Blosc2 compression;
- transform input paths avoid unnecessary bytes copies;
- Lorenzo forward prediction uses a fused Numba kernel;
- Bitshuffle/Bitunshuffle use Numba-compiled kernels with the NumPy path as
  fallback;
- archive ranks large-volume candidates on bounded, spatially spread samples;
- archive uses 7-Zip multithreaded LZMA2 with the sampled transform ranking;
- archive_max now evaluates two ranked candidates with 7-Zip LZMA2 preset 9;
  the older Python-LZMA Top-K path remains available as
  `archive_max_legacy`.

## Streaming and other engines

- `structured_stream` auto-sizes chunks from a target byte budget (default
  8 MiB), supports configurable checkpoint flushing (`--flush-every`) and
  optional `--fsync`;
- LiDAR compression can sample a large field before choosing raw vs XOR
  transform candidates (`--sample-kb`);
- AT3D supports encoder profiles (`--profile fast|balanced|archive`) and
  automatic block-level parallelism (`--jobs 0`, up to 4 workers);
- LiDAR XOR delta avoids extra array copies.

## Benchmarks

The nine-volume benchmark now uses one warm-up pass and five timed runs,
reporting the median:

| Profile | Output | Encode time | Decode time |
|---|---:|---:|---:|
| fast | 42,223,173 B | 0.881 s | 0.234 s |
| balanced | 42,160,403 B | 1.299 s | 0.213 s |
| archive | 37,180,580 B | 25.430 s | 2.198 s |
| archive_max | 36,941,159 B | 41.770 s | 2.147 s |

See `reports/s3d_profiles_median5_report.json` for all repeat timings.

## Install

```bash
python -m pip install s3d-lossless
```

The release also carries the wheel, source distribution and Windows HDF5
filter DLL.
