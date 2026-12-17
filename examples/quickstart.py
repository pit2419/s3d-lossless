import numpy as np

import s3d


arr = np.arange(16 * 16 * 16, dtype=np.float32).reshape(16, 16, 16)

for mode in ("fast", "balanced", "archive", "archive_max"):
    blob = s3d.compress(arr, mode=mode, archive_preset=5)
    restored = s3d.decompress(blob)
    assert restored == arr.tobytes()
    print(mode, len(blob), "bytes")
