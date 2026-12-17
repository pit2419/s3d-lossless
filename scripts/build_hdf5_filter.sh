#!/usr/bin/env bash
# Build the S3D HDF5 filter on Linux/macOS.
# Requires a matching HDF5 development installation and Python blosc2.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${1:-$ROOT/build/s3d_hdf5_filter}"
if [[ "$(uname -s)" == "Darwin" ]]; then
  OUT="${OUT}.dylib"
else
  OUT="${OUT}.so"
fi

HDF5_CFLAGS="${HDF5_CFLAGS:-}"
HDF5_LIBS="${HDF5_LIBS:-}"
if command -v pkg-config >/dev/null 2>&1 && pkg-config --exists hdf5 2>/dev/null; then
  HDF5_CFLAGS="${HDF5_CFLAGS:-$(pkg-config --cflags hdf5)}"
  HDF5_LIBS="${HDF5_LIBS:-$(pkg-config --libs hdf5)}"
else
  HDF5_LIBS="${HDF5_LIBS:--lhdf5}"
fi

BLOSC_DIR="$(python -c 'import blosc2, os; print(os.path.dirname(blosc2.__file__))')"
BLOSC_INC="$BLOSC_DIR/include"
BLOSC_LIB="$(find "$BLOSC_DIR/lib" -maxdepth 1 -type f \( -name 'libblosc2.so*' -o -name 'libblosc2*.dylib' \) | head -n 1)"
if [[ -z "$BLOSC_LIB" ]]; then
  echo "Could not find libblosc2 under $BLOSC_DIR/lib" >&2
  exit 1
fi

mkdir -p "$(dirname "$OUT")"
cc -shared -fPIC -O2 -o "$OUT" "$ROOT/hdf5_s3d_filter.c" \
  $HDF5_CFLAGS -I"$BLOSC_INC" "$BLOSC_LIB" $HDF5_LIBS
echo "built $OUT"
