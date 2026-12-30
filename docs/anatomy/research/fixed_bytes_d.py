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

# 2. FAT32 (1,024-byte cut-out: sector 0 VBR + sector 1 FSInfo from a verified 33 MiB volume)
FAT32 = (
    bytes.fromhex(
        "eb 58 90 43 4f 44 45 58 4c 4d 53 00 02 01 20 00"
        "02 00 00 00 00 f8 00 00 3f 00 ff 00 00 00 00 00"
        "00 08 01 00 10 02 00 00 00 00 00 00 02 00 00 00"
        "01 00 06 00 00 00 00 00 00 00 00 00 00 00 00 00"
        "80 00 29 78 56 34 12 43 4f 44 45 58 46 41 54 33"
        "32 20 46 41 54 33 32 20 20 20"
    )
    + bytes(420)
    + b"\x55\xaa"
    + b"RRaA"
    + bytes(480)
    + bytes.fromhex(
        "72 72 41 61 bf 03 01 00 03 00 00 00 00 00 00 00"
        "00 00 00 00 00 00 00 00 00 00 55 aa"
    )
)  # 1024 B

# 3. exFAT (512-byte Main Boot Sector cut-out from a verified 4 MiB volume)
EXFAT = (
    bytes.fromhex(
        "eb 76 90 45 58 46 41 54 20 20 20 00 00 00 00 00"
        "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
        "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
        "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
        "00 00 00 00 00 00 00 00 00 20 00 00 00 00 00 00"
        "18 00 00 00 08 00 00 00 20 00 00 00 fc 03 00 00"
        "04 00 00 00 78 56 34 12 00 01 00 00 09 03 01 80"
        "00 00 00 00 00 00 00 00"
    )
    + bytes(390)
    + b"\x55\xaa"
)  # 512 B
