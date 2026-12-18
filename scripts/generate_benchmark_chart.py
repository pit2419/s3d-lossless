#!/usr/bin/env python3
"""Generate the benchmark chart from reports/s3d_profiles_median5_report.json."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    p = argparse.ArgumentParser()
    p.add_argument(
        "--report",
        type=Path,
        default=root / "reports" / "s3d_profiles_median5_report.json",
    )
    p.add_argument("--out-dir", type=Path, default=root / "docs" / "assets")
    args = p.parse_args()
    profiles = json.loads(args.report.read_text(encoding="utf-8"))["profiles"]
    names = ["fast", "balanced", "archive", "archive_max"]
    labels = [n if n != "archive_max" else "archive_max" for n in names]
    colors = ["#2a9d8f", "#457b9d", "#e9c46a", "#e76f51"]
    sizes = [profiles[n]["packed_bytes"] / 1e6 for n in names]
    times = [profiles[n]["encode_seconds"] for n in names]
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))
    axes[0].bar(labels, sizes, color=colors)
    axes[0].set_title("Compressed size — 113.0 MB input")
    axes[0].set_ylabel("Compressed size (MB)")
    axes[0].set_ylim(0, max(sizes) * 1.25)
    for i, value in enumerate(sizes):
        axes[0].text(i, value + max(sizes) * 0.015, f"{value:.2f}", ha="center")
    axes[0].axhline(113.016832, linestyle="--", color="gray", label="original")
    axes[0].legend(loc="upper right")
    axes[1].bar(labels, times, color=colors)
    axes[1].set_yscale("log")
    axes[1].set_title("Encode time — 9 real volumes")
    axes[1].set_ylabel("Encode time (s, log scale)")
    for i, value in enumerate(times):
        axes[1].text(i, value * 1.12, f"{value:.2f}", ha="center")
    fig.suptitle(
        "S3D V1 benchmark: 9 real 3D volumes, 113,016,832 bytes total\n"
        "(warm-up + 5-run median)"
    )
    fig.tight_layout()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.out_dir / "benchmark_profiles.png", dpi=160)
    fig.savefig(args.out_dir / "benchmark_profiles.svg")
    print("wrote", args.out_dir / "benchmark_profiles.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
