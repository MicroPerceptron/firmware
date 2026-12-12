# Operator-supplied firmware for Nova

These SHA-256 lists identify decompressed, byte-exact inputs for the NVIDIA L4 and RTX Spark. Acquire the release from its publisher under its accompanying terms. Keep the files and notices on the operator's machine. Only the checksums enter this repository. The redistribution catalog and its image packer consume `manifest.toml`. [Kore firmware distribution ruling](https://github.com/MicroPerceptron/kore/issues/1518#issuecomment-6783304832)

## NVIDIA L4

For PCI `10de:27b8`, use the 570.144 files from the AD104 GSP directory. The AD104 link resolves to AD102, and the common GSP image resolves to GA102. The ELF section for Ada is `.fwsignature_ad10x`. The other four files supply the SEC2 load and unload helpers, bootloader, and scrubber. [Pinned linux-firmware tree](https://gitlab.com/kernel-firmware/linux-firmware/-/tree/050f0a1e3a76d671c073b59c813a4119b610b725/nvidia)

## NVIDIA RTX Spark N1X

NVIDIA identifies the N1X GPU functions as `10de:2e03`, `10de:2e06`, and `10de:2e13`. The DGX Spark GB10 has a separate device ID and signature. The N1X compute inputs are the `firmware/gsp_ga10x.bin` and `firmware/ucodes_ga10x.bin` files from the Linux aarch64 620.85.02 release. The former contains the 4,096-byte `.fwsignature_gb20y` section. The latter uses the NVUCODES container. These pins qualify the package for inspection. Startup also requires a driver that understands its firmware and RM interfaces. [Device IDs](https://github.com/NVIDIA/open-gpu-kernel-modules/blob/f6913565e860631c94879f463d0f3e0a7e7da9e2/README.md) · [NVIDIA firmware family names](https://github.com/NVIDIA/open-gpu-kernel-modules/blob/f6913565e860631c94879f463d0f3e0a7e7da9e2/kernel-open/common/inc/nv-firmware.h)

The [NVIDIA ARM64 installer](https://download.nvidia.com/XFree86/Linux-aarch64/620.85.02/NVIDIA-Linux-aarch64-620.85.02.run) used to produce these pins has SHA-256 `877d18c040c4a02246ef0a58df343dc606a3593adb9fc342bc49e6fd36f8bdf2`. Its `--extract-only` option unpacks files into a local directory. This compute inventory excludes display firmware.

## Verify offline

Set `pins` to the absolute path of this directory before changing directories. Run the matching check from the directory containing the operator's decompressed files. A missing file or a same-size substitution must fail.

```sh
pins="$(pwd)/external/nvidia"
(cd "$L4_FIRMWARE_DIR" && sha256sum --strict --check "$pins/ad104-570.144.sha256")
(cd "$SPARK_FIRMWARE_DIR" && sha256sum --strict --check "$pins/gb20y-620.85.02.sha256")
```
