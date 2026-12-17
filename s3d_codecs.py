#!/usr/bin/env python3
"""Small codec adapter shared by the standalone S3D modules.

This is the subset of codec plumbing that S3D needs.  S3D does not depend on
the AT3D command-line compressor or its container format.
"""

from __future__ import annotations

import bz2
import lzma
import os
import shutil
import subprocess
import tempfile
import zlib

try:
    import zstandard as zstd
except ImportError:  # pragma: no cover
    zstd = None

try:
    import blosc2
except ImportError:  # pragma: no cover
    blosc2 = None

CODEC_STORE = 0
CODEC_ZLIB = 1
CODEC_LZMA = 2
CODEC_BZ2 = 3
CODEC_LZMA_X86 = 4
CODEC_ZSTD = 5
CODEC_BLOSC2 = 6
CODEC_7Z_LZMA2 = 7

CODEC_NAMES = {
    CODEC_STORE: "STORE",
    CODEC_ZLIB: "zlib",
    CODEC_LZMA: "lzma",
    CODEC_BZ2: "bz2",
    CODEC_LZMA_X86: "lzma_x86",
    CODEC_ZSTD: "zstd",
    CODEC_BLOSC2: "blosc2",
    CODEC_7Z_LZMA2: "7z_lzma2",
}

CODEC_IDS = {
    "store": CODEC_STORE,
    "none": CODEC_STORE,
    "raw": CODEC_STORE,
    "zlib": CODEC_ZLIB,
    "lzma": CODEC_LZMA,
    "bz2": CODEC_BZ2,
    "lzma_x86": CODEC_LZMA_X86,
    "bcj_x86": CODEC_LZMA_X86,
    "zstd": CODEC_ZSTD,
    "blosc2": CODEC_BLOSC2,
    "7z": CODEC_7Z_LZMA2,
    "7z_lzma2": CODEC_7Z_LZMA2,
    "lzma2_7z": CODEC_7Z_LZMA2,
}

DEFAULT_CODECS = (
    CODEC_STORE,
    CODEC_ZLIB,
    CODEC_LZMA,
    CODEC_BZ2,
) + ((CODEC_ZSTD,) if zstd is not None else ())


def _seven_zip_path() -> str:
    candidates = [
        shutil.which("7zr"),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools", "7zr.exe"),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools", "7zr"),
    ]
    for candidate in candidates:
        if candidate and os.path.exists(candidate):
            return candidate
    raise RuntimeError("7zr executable was not found")


def seven_zip_available() -> bool:
    try:
        _seven_zip_path()
        return True
    except RuntimeError:
        return False


def _seven_zip_compress(data: bytes, preset: int = 9) -> bytes:
    exe = _seven_zip_path()
    with tempfile.TemporaryDirectory() as td:
        src = os.path.join(td, "payload.bin")
        archive = os.path.join(td, "payload.7z")
        with open(src, "wb") as f:
            f.write(data)
        r = subprocess.run(
            [
                exe,
                "a",
                "-t7z",
                "-m0=LZMA2",
                f"-mx={preset}",
                f"-mmt={os.cpu_count() or 1}",
                "-bso0",
                "-bsp0",
                archive,
                src,
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        if r.returncode != 0:
            raise ValueError(f"7zr encode failed: {r.stderr[-300:]!r}")
        with open(archive, "rb") as f:
            return f.read()


def _seven_zip_decompress(data: bytes) -> bytes:
    exe = _seven_zip_path()
    with tempfile.TemporaryDirectory() as td:
        archive = os.path.join(td, "payload.7z")
        with open(archive, "wb") as f:
            f.write(data)
        r = subprocess.run(
            [exe, "e", "-so", archive],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        if r.returncode != 0:
            raise ValueError(f"7zr decode failed: {r.stderr[-300:]!r}")
        return r.stdout


def encode_payload(data: bytes, codec: int) -> bytes:
    if codec == CODEC_STORE:
        return data
    if codec == CODEC_ZLIB:
        return zlib.compress(data, 6)
    if codec == CODEC_LZMA:
        return lzma.compress(data, preset=6)
    if codec == CODEC_BZ2:
        return bz2.compress(data, 9)
    if codec == CODEC_LZMA_X86:
        filters = [
            {"id": lzma.FILTER_X86},
            {"id": lzma.FILTER_LZMA2, "preset": 6},
        ]
        return lzma.compress(data, format=lzma.FORMAT_XZ, filters=filters)
    if codec == CODEC_ZSTD:
        if zstd is None:
            raise ValueError("zstandard is not installed in this Python environment")
        return zstd.ZstdCompressor(level=3).compress(data)
    if codec == CODEC_BLOSC2:
        if blosc2 is None:
            raise ValueError("blosc2 is not installed in this Python environment")
        return blosc2.compress(
            data,
            typesize=1,
            clevel=3,
            filter=blosc2.Filter.SHUFFLE,
            codec=blosc2.Codec.ZSTD,
        )
    if codec == CODEC_7Z_LZMA2:
        return _seven_zip_compress(data)
    raise ValueError(f"unknown codec: {codec}")


def decode_payload(data: bytes, codec: int) -> bytes:
    try:
        if codec == CODEC_STORE:
            return data
        if codec == CODEC_ZLIB:
            return zlib.decompress(data)
        if codec == CODEC_LZMA:
            return lzma.decompress(data)
        if codec == CODEC_BZ2:
            return bz2.decompress(data)
        if codec == CODEC_LZMA_X86:
            return lzma.decompress(data)
        if codec == CODEC_ZSTD:
            if zstd is None:
                raise ValueError("zstandard is not installed in this Python environment")
            return zstd.ZstdDecompressor().decompress(data)
        if codec == CODEC_BLOSC2:
            if blosc2 is None:
                raise ValueError("blosc2 is not installed in this Python environment")
            return blosc2.decompress(data)
        if codec == CODEC_7Z_LZMA2:
            return _seven_zip_decompress(data)
    except Exception as exc:
        raise ValueError(
            f"failed to decode payload with codec {CODEC_NAMES.get(codec, codec)}: {exc}"
        ) from exc
    raise ValueError(f"unknown codec: {codec}")
