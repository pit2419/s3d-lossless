#!/usr/bin/env python3
"""Download the public nine-volume benchmark used by BENCHMARKS.md.

The script uses scikit-image's public sample data and the public OpenMind
NIfTI files.  It only writes files below ``real_3d_data/``; the large files
are intentionally not committed to the repository.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

import numpy as np
import requests

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / "real_3d_data"

OPENMIND_FILES = {
    "extra/sub-04_inplaneT2.nii.gz": "OpenMind/ds000007/sub-04/anat/sub-04_inplaneT2.nii.gz",
    "extra/sub-04_T1w.nii.gz": "OpenMind/ds000007/sub-04/anat/sub-04_T1w.nii.gz",
    "extra/sub-control17_T1w.nii.gz": "OpenMind/ds000171/sub-control17/anat/sub-control17_T1w.nii.gz",
}
OPENMIND_BASE = "https://huggingface.co/datasets/MIC-DKFZ/OpenMind/resolve/main/"


def save_skimage(name: str, data_dir: Path) -> None:
    from skimage import data

    target = data_dir / f"{name}.npy"
    if target.exists():
        print("exists", target)
        return
    print("fetching scikit-image:", name)
    if name == "brain":
        arr = data.brain()
    elif name == "cells3d":
        arr = data.cells3d()
    elif name == "kidney":
        arr = data.kidney()
    else:
        raise ValueError(name)
    np.save(target, np.ascontiguousarray(arr))
    print("saved", target, arr.shape, arr.dtype)


def save_openmind(data_dir: Path) -> None:
    for rel, remote in OPENMIND_FILES.items():
        target = data_dir / rel
        if target.exists():
            print("exists", target)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        url = OPENMIND_BASE + remote
        print("downloading", url)
        r = requests.get(url, timeout=120, stream=True)
        r.raise_for_status()
        with open(target, "wb") as f:
            for chunk in r.iter_content(1024 * 1024):
                f.write(chunk)
        print("saved", target, os.path.getsize(target))


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--data-dir", type=Path, default=DEFAULT_DATA)
    args = p.parse_args()
    args.data_dir.mkdir(parents=True, exist_ok=True)
    for name in ("brain", "cells3d", "kidney"):
        save_skimage(name, args.data_dir)
    save_openmind(args.data_dir)
    print("done; next: python scripts/reproduce_benchmark.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
