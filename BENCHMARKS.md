# S3D Benchmarks (v1.0.0-beta.1)

This is the first public benchmark snapshot. The goal is to show the
speed/ratio trade-off honestly, not to claim a universal compression win.

## Dataset

Nine real 3-D volumes, **113,016,832 bytes** total:

- brain;
- OpenMind MRI inplaneT2 and two T1w volumes;
- cells3d channel 0 and channel 1;
- kidney channel 0, channel 1 and channel 2.

Dtypes include `uint16`, `int16` and `float32`. Large input files are not
committed to this repository; the source and licensing notes are in the
development repository.

## Profile trade-off

The chart is generated from
[`reports/s3d_profiles_report.json`](reports/s3d_profiles_report.json).

![S3D profile benchmark](docs/assets/benchmark_profiles.png)

| Profile | Compressed bytes | Encode time | Decode time | Encode speed |
|---|---:|---:|---:|---:|
| `fast` | 42,223,173 | 0.858 s | 0.217 s | 125.6 MB/s |
| `balanced` | 42,160,403 | 1.327 s | 0.212 s | 81.2 MB/s |
| `archive` (preset 5) | 37,180,580 | 30.092 s | 2.391 s | 3.58 MB/s |
| `archive_max` | 36,431,932 | 163.995 s | 1.907 s | 0.66 MB/s |

`archive` is the recommended middle ground between `fast` and
`archive_max`; `archive_max` is retained for maximum-ratio offline jobs and
uses the legacy Top-K search.

## Archive preset sweep

The `archive` profile can trade more time for a smaller file:

| `archive_preset` | Compressed bytes | Encode time |
|---:|---:|---:|
| 1 | 39,707,396 | 7.2 s |
| 3 | 39,360,929 | 16.2 s |
| 5 | 37,180,580 | 30.3 s |
| 9 | 36,941,159 | 35.4 s |

## External comparisons

On the same nine-volume test set:

| Method | Output | Relationship |
|---|---:|---|
| S3D `archive_max` | 36,431,932 B | smallest S3D archive |
| S3D `archive` (preset 5) | 37,180,580 B | ~2% larger than archive_max |
| 7-Zip LZMA2 | 37,417,535 B | direct 7-Zip baseline |
| S3D `balanced` | 42,160,403 B | native Blosc2 backend |
| Zstd 19 | 41,602,265 B | high-ratio Zstd baseline |
| S3D `fast` | 42,223,173 B | native Blosc2 backend |
| Blosc2 `SHUFFLE + ZSTD3` | 42,222,813 B | ~same as S3D fast |
| Zstd 3 | 49,081,656 B | fast general-purpose baseline |

The S3D `fast` and `balanced` profiles intentionally sit close to the native
Blosc2 baseline. S3D's larger-ratio gains come from the archive paths and the
3-D-aware candidate selection; the exact gain is data-dependent.

## Held-out check

Four small held-out NIfTI volumes from nibabel test data (709,806 bytes total)
were also compressed and decoded losslessly:

| Profile | Output |
|---|---:|
| `fast` | 209,987 B |
| `balanced` | 209,987 B |
| `archive` | 198,564 B |
| `archive_max` | 197,796 B |

Full details are in
[`reports/s3d_validation_report.json`](reports/s3d_validation_report.json).

## Reproduce

The core API is in [`s3d.py`](s3d.py); install dependencies with
`python -m pip install -r requirements.txt` and run
`python examples/quickstart.py`.

The benchmark numbers are from the development machine
(Windows x64, Python 3.12, 8 logical CPUs). Timings are single-run wall-clock
measurements and will vary by hardware, data, and cache state.

To reproduce the nine-volume profile table:

```bash
python scripts/download_benchmark_data.py
python scripts/reproduce_benchmark.py
```

The first command fetches the public scikit-image and OpenMind files into
`real_3d_data/`; the second writes
`reports/reproduced_s3d_profiles_report.json`.

`archive` reproduction requires `7zr` (7-Zip CLI). If it is unavailable,
S3D falls back to its slower built-in LZMA path, so the archive size/time
will not match the table above.
