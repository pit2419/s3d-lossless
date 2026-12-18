# S3D

**S3D 面向三维科学/医学数值数组的逐位无损压缩器。**
适合 CT/MRI、显微图像栈、仿真网格等有明确 dtype 和 `(z, x, y)` 布局的
三维数值数据；它不是通用文件压缩器。技术上，任意字节都可以重新映射成三维
字节数组后交给 S3D 做无损压缩，但对文本、图片、视频和已经压缩过的媒体，
它一般不如专用工具；这些格式往往已有熵编码，再次无损压缩收益很小。

**汽车和 LiDAR 数据：** 汽车点云应使用完整仓库中的独立 `lidar_engine`，
不是 S3D。S3D 潜在可以处理本身已经是 typed 三维数组的汽车数据（例如
organized range image 或三维传感器张量），但本仓库没有做过汽车数据基准；
不要把它当成已验证的汽车点云格式。

项目主页：<https://pit2419.github.io/s3d-lossless/>  
基准展示：[`BENCHMARKS.md`](BENCHMARKS.md)  
发布说明：[`RELEASE_NOTES_v1.0.0-beta.4.md`](RELEASE_NOTES_v1.0.0-beta.4.md)

**选哪个档？** 要快用 `fast`，常规归档用 `archive`，想再多省一点用
`balanced`，只有特别在意体积、不在意耗时的时候才用 `archive_max`。

## 通俗地说

S3D 接收一个有明确 dtype 和三维形状的数组，先把字节或比特重新排列，
让相似数值的对应位更靠近，再交给成熟的通用无损编码器压缩。容器里保存
了 dtype、形状、变换、编码器和校验信息，因此解码后能逐字节恢复原始数组。
底层编码器是成熟工具；S3D 的主要工作是面向三维数据的可逆预处理，以及
围绕它的档位选择和调度。

## 功能

- S3D V1 容器：dtype、shape、transform、codec、CRC-32；
- 可逆变换：NONE、Byte Shuffle、Bitshuffle、三维 Lorenzo、Sparse；
- 四档：
  - `fast`：Blosc2 原生 shuffle + Zstd；
  - `balanced`：Blosc2 原生 shuffle/bitshuffle；
  - `archive`：7-Zip 多线程 LZMA2，默认 preset 5；大体积数据用有限的
    z 层抽样评估候选变换；
  - `archive_max`：抽样排序后取 Top-2 候选，使用 7-Zip 多线程 LZMA2
    preset 9；旧的 Python-LZMA Top-K 路径保留为 `archive_max_legacy`；
- 逐位保留 float32 的 NaN payload、正负零和特殊位模式；
- 独立解码器、分块流式/断点续传、HDF5/Zarr 适配、原生 HDF5 filter 源码
  和预编译 Windows DLL。

## 从 git 开始

```bash
git clone https://github.com/pit2419/s3d-lossless.git
cd s3d-lossless
python -m pip install -r requirements.txt
python examples/quickstart.py
python -m unittest discover -s tests -p "test_*.py"
```

PyPI 发布后可直接：

```bash
python -m pip install s3d-lossless
```

在 PyPI 发布之前，可以安装 GitHub Release 附带的 wheel。

本地可编辑安装：

```bash
python -m pip install -e .
```

```python
import numpy as np
import s3d

arr = np.arange(16 * 16 * 16, dtype=np.float32).reshape(16, 16, 16)
blob = s3d.compress(arr, mode="fast")
assert s3d.decompress(blob) == arr.tobytes()
```

原始字节输入需要显式给出 `dtype` 和 `shape=(nx, ny, nz)`。

## 性能

9 个真实三维体数据，总计 113,016,832 字节：

| 档位 | 输出 | 编码时间 | 解码时间 |
|---|---:|---:|---:|
| fast | 42,223,173 B | 0.88 s | 0.23 s |
| balanced | 42,160,403 B | 1.30 s | 0.21 s |
| archive | 37,180,580 B | 25.43 s | 2.20 s |
| archive_max | 36,941,159 B | 41.77 s | 2.15 s |

表中数字来自一次预热加五次计时后的中位数。`archive_max` 现在和
`archive` 一样使用多线程 7-Zip LZMA2，但对抽样排序后的两个候选使用
preset 9。旧的 Python-LZMA Top-K 路径仍保留为 `archive_max_legacy`，
用于需要最大压缩率的实验；它在原报告中是 36,431,932 B / 163.99 s。

详细数字见 `reports/s3d_profiles_median5_report.json`。`archive` 需要 `7zr`，
否则会退回较慢的内置 LZMA 路径。

## 文档

- [S3D_FORMAT_V1.md](S3D_FORMAT_V1.md)：完整格式规范；
- [HDF5_FILTER.md](HDF5_FILTER.md)：原生 HDF5 filter 构建；
- [s3d_independent.py](s3d_independent.py)：独立解码器；
- [structured_stream.py](structured_stream.py)：分块流式容器；支持
  `--flush-every` 检查点间隔（默认每 4 个区块）和可选 `--fsync` 持久化；
- [hdf5_s3d.py](hdf5_s3d.py)、[s3d_zarr_codec.py](s3d_zarr_codec.py)：HDF5/Zarr 适配。

## 状态

这是研究/工程 Beta，不是成熟商业产品。原生 HDF5 插件目前只覆盖
fast/balanced；跨平台 CI 还需要在 Linux/macOS 实际运行；更大规模外部
数据验证仍在继续。

## 许可证

Apache-2.0；第三方组件仍遵循各自许可证。
