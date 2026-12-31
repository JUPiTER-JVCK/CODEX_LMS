"""Build and verify a 512-byte legacy Master Boot Record (MBR) sector cut-out."""

from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile

from fixed_bytes_d import MBR
from research_model import Sample, require


def make_sample():
    b = MBR
    s = Sample("sample_mbr_lba0.bin", "mbr")

    s.group("Bootstrap area")
    s.add("gap", "Bootstrap code", "440 zero bytes",
          "Empty x86 bootstrap area (bytes 0–439; no executable code in this sample).", b[0:440])

    s.group("Disk signature")
    s.add("hdr", "Disk signature", "0x12345678",
          "Optional 32-bit little-endian UniqueMBRDiskSignature used by the OS.", b[440:444])
    s.add("gap", "Unknown", "0x0000",
          "Two-byte field named Unknown in the UEFI legacy MBR table (zero in a Protective MBR and in this sample).", b[444:446])

    s.group("Partition table")
    s.add("hdr", "Entry 1 boot indicator", "0x80 (bootable)",
          "0x80 marks the active/bootable legacy partition; 0x00 is inactive.", b[446:447])
    s.add("hdr", "Entry 1 starting CHS", "C=0, H=32, S=33 (20 21 00)",
          "Legacy 3-byte cylinder-head-sector start address for LBA 2048.", b[447:450])
    s.add("hdr", "Entry 1 OS type", "0x0C (FAT32 LBA)",
          "Partition type byte identifying a FAT32 LBA partition (PARTITION_FAT32_XINT13).", b[450:451])
    s.add("hdr", "Entry 1 ending CHS", "C=0, H=65, S=1 (41 01 00)",
          "Legacy 3-byte cylinder-head-sector end address for LBA 4095.", b[451:454])
    s.add("len", "Entry 1 starting LBA", "2048",
          "Little-endian uint32 starting logical block address (1 MiB offset).", b[454:458])
    s.add("len", "Entry 1 size in LBA", "2048 sectors (1 MiB)",
          "Little-endian uint32 partition length in 512-byte sectors.", b[458:462])
    s.add("gap", "Partition entry 2", "16 zero bytes",
          "Unused second primary partition slot.", b[462:478])
    s.add("gap", "Partition entry 3", "16 zero bytes",
          "Unused third primary partition slot.", b[478:494])
    s.add("gap", "Partition entry 4", "16 zero bytes",
          "Unused fourth primary partition slot.", b[494:510])

    s.group("Boot signature")
    s.add("sig", "MBR signature", "0x55 0xAA (0xAA55)",
          "Mandatory 2-byte end-of-sector signature validating the MBR.", b[510:512])

    s.step("Bootstrap area", "Bytes 0–439 hold optional legacy BIOS boot code (all zero here so no executable code is present).")
    s.step("Disk signature", "Bytes 440–445 carry the 4-byte disk signature (0x12345678) and 2 Unknown bytes (zero in this sample).")
    s.step("Partition table", "Bytes 446–509 hold four 16-byte primary partition entries; entry 1 defines a bootable FAT32 LBA partition at LBA 2048 for 2048 sectors.")
    s.step("Boot signature", "Bytes 510–511 end the sector with 0x55 0xAA (little-endian 0xAA55).")
    return s


def verify(s):
    b = bytes(s.data)
    require(len(b) == 512, "MBR must be 512 bytes")
    require(b[510:512] == b"\x55\xaa", "Bad MBR signature")
    disk_sig, = struct.unpack_from("<I", b, 440)
    require(disk_sig == 0x12345678, "Unexpected disk signature")
    boot, _, ostype, _, start_lba, size_lba = struct.unpack_from("<B3sB3sII", b, 446)
    require((boot, ostype, start_lba, size_lba) == (0x80, 0x0C, 2048, 2048), "Partition 1 mismatch")
    require(b[462:510] == bytes(48), "Entries 2-4 must be empty")
    if shutil.which("mmls"):
        with tempfile.TemporaryDirectory() as td:
            img = Path(td) / "disk.img"
            img.write_bytes(b + bytes(4096 * 512 - 512))
            res = subprocess.run(["mmls", str(img)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            require("0000002048" in res.stdout and "0000004095" in res.stdout and "0x0c" in res.stdout,
                    f"mmls output unexpected: {res.stdout}")
            print("PASS mmls (Sleuth Kit)", file=sys.stderr)
    else:
        print("SKIP mmls: command not installed", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
