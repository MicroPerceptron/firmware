#!/usr/bin/env python3
"""Verify the RTX Spark GB20B production helpers in operator-supplied R620 source."""
import argparse
import hashlib
from pathlib import Path
import re
import struct
import sys
import zlib

BOOT = "kgspGetBinArchiveGspRmBoot_GB20B"
FMC = "kgspGetBinArchiveGspRmFmcGfwProdSigned_GB20B"
SOURCES = {
    BOOT: "04c95deb516464c3c34f1cc0801acdf2bd51e6416c48957d13a928a5f6288251",
    FMC: "83d79d9088f0300896ad87f1cf3b22e1f68476d35793d769a30b7cae30b2953c",
}
# Source, C label, vendor filename stem, decoded size, stored size, SHA-256.
PARTS = (
    (BOOT, "IMAGE_PROD", "image", 286720, 286720, "595b499242358943b3f150c33721383ed7dba8ae045bb19b21ec346ffbfc1b72"),
    (BOOT, "DESC_PROD", "desc", 96, 29, "6f4f27ca6c54b9bfdf85d29d0c863796aca8bfd336f17bfe450a3c811e1cd0cd"),
    (FMC, "IMAGE", "gfw_image", 284232, 284232, "2b88f392723d2dc6dcf4745b870ae3c02e41c98854c08350a222edb531a9f9e6"),
    (FMC, "HASH", "gfw_hash", 48, 48, "e8207dbdad2c48ab65ec57db9ce5f30ca82323646d9fe666d33c4986bac17804"),
    (FMC, "SIG", "gfw_sig", 384, 384, "46203d8a64cae52f62df498fb5d86e79b9b964e214bad11ad255c8e66f8acd98"),
    (FMC, "PKEY", "gfw_pub_key", 384, 384, "54076b108ad3da65e09f675d88efd553340a0c0653cf13372f4e30dd6ab17e7c"),
)


def verified_parts(directory):
    sources = {}
    for name, pin in SOURCES.items():
        path = directory / f"g_bindata_{name}.c"
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != pin:
            raise ValueError(f"source digest mismatch: {path.name}")
        sources[name] = data.decode("ascii")
    result = {}
    for name, label, stem, size, stored, digest in PARTS:
        symbol = name.replace("GetBin", "Bin") + "_BINDATA_LABEL_UCODE_" + label + "_data"
        match = re.search(rf"\b{symbol}\[\]\s*=\s*\{{([^}}]+)\}};", sources[name])
        if match is None:
            raise ValueError(f"missing array: {symbol}")
        words = re.findall(r"0x([0-9a-fA-F]+)ULL", match[1])
        if len(words) != (stored + 7) // 8:
            raise ValueError(f"array length mismatch: {symbol}")
        data = b"".join(struct.pack("<Q", int(word, 16)) for word in words)[:stored]
        if size != stored:
            data = zlib.decompress(data, wbits=-15)
        if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"component digest mismatch: {symbol}")
        result[f"g_gsp_gb20b_dyn_prd_{stem}.bin"] = data
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("generated", type=Path, help="operator checkout's src/nvidia/generated directory")
    parser.add_argument("--part", help="emit one verified component to stdout (binary)")
    args = parser.parse_args()
    parts = verified_parts(args.generated)
    if args.part is None:
        for name, data in parts.items():
            print(hashlib.sha256(data).hexdigest(), name, sep="  ")
    elif args.part in parts:
        sys.stdout.buffer.write(parts[args.part])
    else:
        raise ValueError(f"unknown component: {args.part}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, zlib.error) as error:
        sys.exit(f"Spark qualification failed: {error}")
