#!/usr/bin/env python3
"""Reproduce the nine-volume S3D profile benchmark reported in BENCHMARKS.md."""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import s3d_codecs as codecs
import structured_engine as engine


def load_cases(data_dir: Path):
    cases = []
    brain = np.load(data_dir / "brain.npy")
    cases.append(("brain", brain, "uint16"))
    import nibabel as nib
    for name in ("sub-04_inplaneT2", "sub-04_T1w", "sub-control17_T1w"):
        img = nib.load(data_dir / "extra" / f"{name}.nii.gz")
        arr = np.asanyarray(img.dataobj)
        if arr.ndim == 4 and arr.shape[-1] == 1:
            arr = arr[..., 0]
        cases.append((name, arr, str(arr.dtype)))
    cells = np.load(data_dir / "cells3d.npy")
    for ch in range(cells.shape[1]):
        cases.append((f"cells3d_ch{ch}", cells[:, ch, :, :], "uint16"))
    kidney = np.load(data_dir / "kidney.npy")
    for ch in range(kidney.shape[3]):
        cases.append((f"kidney_ch{ch}", kidney[:, :, :, ch], "uint16"))
    return cases


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--data-dir", type=Path, default=ROOT / "real_3d_data")
    p.add_argument(
        "--out",
        type=Path,
        default=ROOT / "reports" / "reproduced_s3d_profiles_report.json",
    )
    p.add_argument("--profiles", default="fast,balanced,archive,archive_max")
    p.add_argument("--archive-preset", type=int, default=5)
    p.add_argument("--warmup", type=int, default=1)
    p.add_argument("--repeats", type=int, default=5)
    args = p.parse_args()
    profiles = [x.strip() for x in args.profiles.split(",") if x.strip()]
    transforms = tuple(sorted(engine.TRANSFORM_NAMES))
    cases = []
    for name, arr, dtype_name in load_cases(args.data_dir):
        arr = np.ascontiguousarray(arr)
        cases.append(
            (
                name,
                arr.tobytes(),
                dtype_name,
                (arr.shape[1], arr.shape[2], arr.shape[0]),
            )
        )
    results = {}
    for profile in profiles:
        encode_runs = []
        decode_runs = []
        packed_total = 0
        raw_total = sum(len(raw) for _, raw, _, _ in cases)
        lossless = True
        for repeat in range(args.warmup + args.repeats):
            encode_total = 0.0
            decode_total = 0.0
            packed_total = 0
            for _name, raw, dtype_name, shape in cases:
                t0 = time.perf_counter()
                blob, _info = engine.compress_raw(
                    raw,
                    dtype_name,
                    shape,
                    transforms,
                    codecs.DEFAULT_CODECS,
                    selection="fast",
                    profile=profile,
                    archive_preset=args.archive_preset,
                )
                t1 = time.perf_counter()
                restored, _ = engine.decompress_raw(blob)
                t2 = time.perf_counter()
                encode_total += t1 - t0
                decode_total += t2 - t1
                packed_total += len(blob)
                lossless = lossless and restored == raw
            if repeat >= args.warmup:
                encode_runs.append(encode_total)
                decode_runs.append(decode_total)
        encode = statistics.median(encode_runs)
        decode = statistics.median(decode_runs)
        results[profile] = {
            "raw_bytes": raw_total,
            "packed_bytes": packed_total,
            "warmup": args.warmup,
            "repeats": args.repeats,
            "encode_seconds": encode,
            "decode_seconds": decode,
            "encode_seconds_runs": encode_runs,
            "decode_seconds_runs": decode_runs,
            "encode_mb_s": raw_total / 1048576 / encode if encode else 0.0,
            "decode_mb_s": raw_total / 1048576 / decode if decode else 0.0,
            "lossless": lossless,
        }
        print(profile, results[profile])
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump({"profiles": results}, f, ensure_ascii=False, indent=2)
    print("report:", args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
