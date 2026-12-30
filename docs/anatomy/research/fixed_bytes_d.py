"""Frozen Wave D sample bytes so checkers never depend on external tool versions."""

# 1. MBR (512-byte LBA 0 cut-out from a verified 2 MiB / 4,096-sector disk image)
MBR = (
    bytes(440)
    + bytes.fromhex(
        "78 56 34 12 00 00"
        "80 20 21 00 0c 41 01 00 00 08 00 00 00 08 00 00"
        + "00 " * 48
        + "55 aa"
    )
)  # 512 B
