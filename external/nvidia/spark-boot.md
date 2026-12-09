# RTX Spark N1X production boot components

NVIDIA's R620.85.02 open driver carries the GB20B production boot image, descriptor and four signed FMC components in two generated C files. The boot descriptor uses 29 bytes of raw DEFLATE for 96 decoded bytes. The other five components are stored as little-endian 64-bit words. This inventory complements the [operator firmware package pins](https://github.com/MicroPerceptron/firmware/pull/5). The GPU IDs and GB20Y GSP signature identify the RTX Spark N1X family. DGX Spark uses GB10.

Acquire the two generated C files from the pinned source under NVIDIA's accompanying terms. Keep the original filenames and notices. The verifier checks the whole-file SHA-256 of both inputs before interpreting the arrays. It then checks the decoded size and SHA-256 of all six production components. The default command prints a checksum list suitable for `sha256sum --check`. [Production boot source](https://github.com/NVIDIA/open-gpu-kernel-modules/blob/f6913565e860631c94879f463d0f3e0a7e7da9e2/src/nvidia/generated/g_bindata_kgspGetBinArchiveGspRmBoot_GB20B.c) · [Production signed FMC source](https://github.com/NVIDIA/open-gpu-kernel-modules/blob/f6913565e860631c94879f463d0f3e0a7e7da9e2/src/nvidia/generated/g_bindata_kgspGetBinArchiveGspRmFmcGfwProdSigned_GB20B.c)

```sh
python3 external/nvidia/spark_helpers.py "$NVIDIA_SOURCE/src/nvidia/generated"
```

To stage a component locally, supply its printed filename with `--part`. Binary output starts only after all six inputs verify. The tool has no network, install or device-access step. A successful verification establishes file identity. Hardware root-of-trust verification, the ARM64 host interface and GSP startup still require bring-up on the Spark.
