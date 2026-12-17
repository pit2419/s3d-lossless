# Introducing S3D: bit-exact lossless compression for 3-D numerical arrays

Scientific and medical imaging data often lives as typed 3-D arrays:
CT/MRI volumes, microscopy stacks, simulation grids, and other
`(z, x, y)` numeric tensors. General-purpose compressors can reduce these
files, but they do not know that the input is a 3-D array with a fixed dtype
and shape. S3D is a small research/engineering project that explores a
narrower question:

> Can a 3-D-aware lossless compressor offer useful speed/ratio trade-offs
> while remaining simple enough to decode independently and integrate with
> HDF5 and Zarr?

S3D is not a replacement for Zstandard, LZMA, or Blosc2, and it is not a
general-purpose archive format. It is a focused compressor for one data class.

## What S3D does

S3D stores one typed volume in a compact container:

```text
magic | version | dtype | transform | codec | shape |
original size | payload size | CRC-32 | payload
```

Before the final codec, S3D can apply reversible transforms:

- **Byte Shuffle** and **Bitshuffle** to group bytes/bits of the same
  significance;
- **3-D Lorenzo prediction** for integer grids;
- **Sparse coordinate coding** for genuinely sparse arrays;
- **None** as the safe fallback.

The compressed payload can use STORE, zlib, LZMA, bzip2, Zstandard, Blosc2,
or 7-Zip LZMA2. The container records the final transform and codec, so the
decoder does not need to guess.

The important correctness property is **bit-exact losslessness**. For
`float32` and `float64`, S3D preserves the original bit pattern, including
signed zero, infinities, and NaN payloads. No implicit scaling or numerical
conversion happens during compression or decompression.

## Four profiles instead of one compromise

S3D exposes four policies:

| Profile | Backend | Intent |
|---|---|---|
| `fast` | native Blosc2 shuffle + Zstd | speed-first |
| `balanced` | native Blosc2 shuffle/bitshuffle | small extra ratio for modest cost |
| `archive` | 7-Zip multithreaded LZMA2, cheap transform ranking | recommended archive setting |
| `archive_max` | exhaustive legacy S3D candidate search | maximum ratio offline |

The profile is not stored as a separate format: it only affects the
encoder's choices. The resulting file still uses the same S3D V1 header.

`archive` is configurable with `--archive-preset` (or the
`archive_preset` parameter). Preset 5 is the default compromise; smaller
presets are faster and larger, while preset 9 is closer to the old
maximum-ratio path.

## First benchmark snapshot

The first benchmark used nine real volumes totaling 113,016,832 bytes:
brain, MRI T1w/inplaneT2, two microscopy channels, and three kidney
channels.

![S3D profile benchmark](../docs/assets/benchmark_profiles.png)

| Profile | Output | Encode time | Decode time |
|---|---:|---:|---:|
| fast | 42,223,173 B | 0.858 s | 0.217 s |
| balanced | 42,160,403 B | 1.327 s | 0.212 s |
| archive (preset 5) | 37,180,580 B | 30.092 s | 2.391 s |
| archive_max | 36,431,932 B | 163.995 s | 1.907 s |

For context, direct 7-Zip LZMA2 produced 37,417,535 B, Zstd 19 produced
41,602,265 B, and Blosc2 SHUFFLE+ZSTD3 produced 42,222,813 B on the same
data.

The fast profile is intentionally close to Blosc2's own speed and output
size. The more interesting ratio gains come from the archive paths and
from selecting transforms per volume. This is not a claim that S3D beats
every general-purpose codec; the results are data-dependent and the sample
is still small.

## Why an independent decoder?

The project includes a second decoder that does not import the encoder or
AT3D's container code. It implements the S3D V1 specification directly and
is tested against every transform and codec family.

That matters for a compression format: if the only decoder shares the
encoder's internal assumptions, a format specification can accidentally
omit information needed for interoperability. The independent decoder is
also a step toward a portable format rather than a Python-only script.

## HDF5 and Zarr

Scientific users usually do not want to export arrays to a separate file
format. The repository therefore includes:

- an application-level HDF5 chunk wrapper;
- a Zarr/numcodecs codec;
- a native HDF5 filter plugin source using Blosc2 for the fast/balanced
  backend (filter ID 32001).

The native HDF5 plugin is currently a fast/balanced implementation. Archive
and archive_max remain supported by the application-level wrapper. This is
an explicit boundary of the current release, not a hidden limitation.

## What is new, and what is not

S3D does not claim to invent Byte Shuffle, Bitshuffle, 3-D Lorenzo
prediction, sparse coding, Zstandard, LZMA2, Blosc2, or HDF5 filter plugins.
Those are established components and the project should be honest about
that.

The contribution here is a small, tested system that combines:

- a reversible 3-D numeric transform pipeline;
- profile-level speed/ratio control;
- a frozen, documented container;
- bit-exact float handling and CRC checking;
- an independent decoder;
- HDF5/Zarr integration experiments.

Whether that combination is novel enough for a patent or paper is a separate
question. For adoption, the more relevant question is simpler: does it work
on real data, and is it easy to try?

## Try it

```bash
python -m pip install -r requirements.txt
python examples/quickstart.py
```

```python
import numpy as np
import s3d

arr = np.arange(16 * 16 * 16, dtype=np.float32).reshape(16, 16, 16)
blob = s3d.compress(arr, mode="fast")
assert s3d.decompress(blob) == arr.tobytes()
```

Repository: <https://github.com/pit2419/s3d-lossless>

Format specification: [S3D_FORMAT_V1.md](../S3D_FORMAT_V1.md)

Benchmark details: [BENCHMARKS.md](../BENCHMARKS.md)

If you work with 3-D scientific or medical arrays, the most useful feedback
is a real dataset test: what ratio did you get, how fast was it, and where
did the transform/codec choice fail? That kind of feedback is more valuable
than a headline compression number.
