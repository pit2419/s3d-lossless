# S3D Benchmarks (v1.0.0-beta.5)

This is the public benchmark snapshot for v1.0.0-beta.5. The goal is to show
the speed/ratio trade-off honestly, not to claim a universal compression win.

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
[`reports/s3d_profiles_median5_report.json`](reports/s3d_profiles_median5_report.json).

![S3D profile benchmark](docs/assets/benchmark_profiles.png)

| Profile | Compressed bytes | Encode time | Decode time | Encode speed |
|---|---:|---:|---:|---:|
| `fast` | 42,223,173 | 0.881 s | 0.234 s | 122.3 MB/s |
| `balanced` | 42,160,403 | 1.299 s | 0.213 s | 83.0 MB/s |
| `archive` (preset 5) | 37,180,580 | 25.430 s | 2.198 s | 4.24 MB/s |
| `archive_max` | 36,941,159 | 41.770 s | 2.147 s | 2.58 MB/s |

The table reports the median of one warm-up pass plus five measured runs
(`reports/s3d_profiles_median5_report.json`). `archive_max` now uses
multithreaded 7-Zip LZMA2 preset 9 over two ranked candidate transforms.
The legacy Python-LZMA Top-K path remains available as
`archive_max_legacy` for maximum-ratio experiments.

## Archive preset sweep

The `archive` profile can trade more time for a smaller file. The preset
sweep below is an earlier single-run tuning sweep; the median archive result
for preset 5 is 25.430 s in the table above.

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
| S3D `archive_max` | 36,941,159 B | multithreaded 7-Zip LZMA2 preset 9 |
| S3D `archive` (preset 5) | 37,180,580 B | ~0.65% larger than archive_max |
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
| `archive_max` | 198,365 B |

Full details are in
[`reports/s3d_validation_report.json`](reports/s3d_validation_report.json).

## Reproduce

The core API is in [`s3d.py`](s3d.py); install dependencies with
`python -m pip install -r requirements.txt` and run
`python examples/quickstart.py`.

The median benchmark numbers are from the development machine
(Windows x64, Python 3.12, 8 logical CPUs), using one warm-up pass and five
timed repetitions. Timings vary by hardware, data, and cache state.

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
