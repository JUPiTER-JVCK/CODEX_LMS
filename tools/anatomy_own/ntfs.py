#!/usr/bin/env python3
"""Generate packages/anatomy/own/ntfs.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "ntfs",
        name="NTFS",
        category="disks",
        exts=["img", "ntfs"],
        mime="application/octet-stream",
        summary=(
            "Microsoft’s New Technology File System (`NTFS`) describes every file, directory and "
            "metadata object as a `FILE` record (usually 1,024 bytes; the boot sector gives the "
            "exact size) inside the Master File Table (`$MFT`), reached from a 512-byte Volume "
            "Boot Record (`NTFS    `) at sector 0."
        ),
        sample_note=(
            "Both samples are cut-outs taken from a full 4 MiB (4,194,304-byte, 8,192-sector, "
            "4 KiB/cluster) synthetic NTFS volume created with `mkntfs` and verified with "
            "`ntfsinfo -m`, `fsstat` and `istat 0`: `sample_ntfs_boot.bin` (512 bytes, original "
            "offset 0) is the Volume Boot Record (with bytes 80 to 509 zeroed so it contains no "
            "executable code), and `sample_ntfs_mft0.bin` (1,024 bytes, "
            "original offset 16,384 = cluster 4) is MFT record #0 (`$MFT`). Neither cut-out can "
            "be opened as a disk on its own. Opening a volume image of your own shows its raw "
            "bytes; this sheet has no built-in parser for other NTFS images."
        ),
        sample_label="Volume Boot Record cut-out from a 4 MiB volume (512 bytes, offset 0)",
        sample_meta={
            "sample": (
                "Volume Boot Record cut-out (512 bytes, offset 0)",
                "Sector 0 cut-out from a 4 MiB synthetic mkntfs NTFS volume (cannot be opened as a disk).",
            ),
            "mft0": (
                "$MFT record #0 cut-out (1,024 bytes, original offset 16,384)",
                "Master File Table record #0 cut-out from cluster 4 of the same 4 MiB volume (cannot be opened as a disk).",
            ),
        },
        spec_intro=[
            "Microsoft has not published a full official on-disk NTFS specification. This sheet follows Joachim Metz’s public `libfsntfs` New Technologies File System (NTFS) format documentation.",
        ],
        spec_mapped=[
            "Sample 1 (Volume Boot Record): `EB 52 90`, OEM ID `NTFS    `, 512-byte sectors, 8 sectors per cluster (4 KiB), `8,191` total sectors, `$MFT` at `LCN 4`, `$MFTMirr` at `LCN 511`, `Clusters per MFT record` `-10` (`0xF6`, 1,024 bytes), volume serial `0x123456789ABCDEF0`, `430 zero bytes` (checksum field and boot code area, no executable code) and `0x55 0xAA`.",
            "Sample 2 (`$MFT` record #0): `FILE` signature, Update Sequence Array (`USA`) at offset 48 (`USN 0x0002`), `IN_USE` flag (`0x0001`), `$STANDARD_INFORMATION` (`0x10`), `$FILE_NAME` (`0x30`, `$MFT`), non-resident `$DATA` (`0x80`, run `11 07 04 00`), non-resident `$BITMAP` (`0xB0`, run `11 01 02 00` pointing to cluster 2), `0xFFFFFFFF` end marker and matching `0x0002` sector fixups at offsets 510 and 1022.",
        ],
        spec_limits=[
            "Microsoft does not publish a complete official on-disk NTFS specification; this summary relies on public reverse-engineering documentation (`libfsntfs`).",
            "Small file payloads can live directly inside an MFT record as a resident `$DATA` attribute, while larger files and `$MFT`’s own `$BITMAP` here store non-resident cluster runlists (in this volume the `$MFT` bitmap lies in cluster 2 and begins `ff ff 00 07`).",
            "`Clusters per MFT record` (`ClustersPerFileRecordSegment`) is a signed byte: negative values encode 2 to the power of |n| bytes (`-10` / `0xF6` gives 2 to the power of 10 = 1,024 bytes).",
            "Both samples are cut-outs from a 4 MiB `mkntfs` volume (`sample_ntfs_boot.bin` at offset 0, `sample_ntfs_mft0.bin` at original offset 16,384) and cannot be opened as a disk. Bytes 80 to 509 of the boot sector (the checksum field and boot code area) are zero in this sample, which contains no executable code.",
            "This sheet maps its built-in generated samples only. Opening another volume image shows raw bytes.",
        ],
        spec_links=[
            ("libfsntfs: New Technologies File System (NTFS) format specification", "https://raw.githubusercontent.com/libyal/libfsntfs/main/documentation/New%20Technologies%20File%20System%20(NTFS).asciidoc"),
        ],
        faq=[
            ("Why is `Clusters per MFT record` (`ClustersPerFileRecordSegment`) stored as `-10` (`0xF6`)?",
             "When a file record is smaller than one cluster (1,024 bytes vs 4,096 bytes), NTFS stores the size as a negative power of two: `0xF6` is `-10` in two’s complement, meaning 2 to the power of 10 = 1,024 bytes."),
            ("What is the Update Sequence Array (USA) in an MFT record?",
             "NTFS overwrites the last two bytes of each 512-byte sector in an MFT record (offsets 510 and 1022) with a shared 16-bit Update Sequence Number (`0x0002` here), saving the original bytes in the USA at offset 48. The reader checks each protected sector ending against the USA sequence word before restoring the saved bytes; a mismatch can indicate a torn write."),
            ("How does a non-resident `$DATA` runlist encode cluster locations?",
             "Each run opens with a header byte whose low nibble is the byte width of the run length and high nibble is the byte width of the signed LCN offset. Here `$DATA` uses `11 07 04 00` (1-byte length 7 clusters, 1-byte offset +4 = LCN 4), and `$BITMAP` uses `11 01 02 00` (1 cluster at LCN 2, where the bitmap begins `ff ff 00 07`)."),
            ("Does NTFS include a checksum?",
             "No general CRC covers the VBR, MFT records or file data. Instead, MFT records and index blocks use the 2-byte per-sector Update Sequence Array (USA) to detect torn writes, and the `$LogFile` journal protects metadata consistency."),
        ],
        links=[
            ("libfsntfs: New Technologies File System (NTFS) format specification", "https://raw.githubusercontent.com/libyal/libfsntfs/main/documentation/New%20Technologies%20File%20System%20(NTFS).asciidoc"),
        ],
        imhex_topic="Disk and file systems/NTFS",
        posters=[],
        home=[],
    )
