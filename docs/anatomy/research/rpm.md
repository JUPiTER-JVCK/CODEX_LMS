# RPM

**Summary.** [SOURCE 1] An RPM version 4 package contains a lead, signature header, main header and compressed archive payload. The main header stores package metadata and a list of its files.

**Extension and MIME type.** [SOURCE 4] `.rpm`, commonly `application/x-rpm`.

**Specification.** [SOURCE 1] RPM project's *Version 4 File Format*. [SOURCE 2] Its digest documentation describes the scopes of the integrity fields, and its tag documentation gives the numeric fields.

**Posters.** [TESTED] `rpm`.

## Structure

[TESTED] The 2,046-byte unsigned codex-sample package holds one text file and has no scriptlets or executable files. The checker builds the header, recomputes its digests and decompresses the fixed gzip payload to verify its cpio bytes.

[TESTED] This fixture is for inspection. Please read it, do not run it.

Run `python3 docs/anatomy/research/rpm-check.py` to emit and check this specimen.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | sig | Lead magic | [TESTED] ED AB EE DB. Identifies an RPM package. |
| 4 | 1 | hdr | Lead major version | [TESTED] 3. Historical lead version. |
| 5 | 1 | hdr | Lead minor version | [TESTED] 0. Historical lead minor version. |
| 6 | 2 | hdr | Package type | [TESTED] 0 (binary package). Binary RPM rather than source RPM. |
| 8 | 2 | hdr | Legacy architecture code | [TESTED] 255. Legacy field. Use the main header architecture. |
| 10 | 66 | str | Legacy package name | [TESTED] codex-sample-1-1. NUL-terminated and padded with zeros. |
| 76 | 2 | hdr | Legacy OS code | [TESTED] 1. Legacy operating-system field. |
| 78 | 2 | hdr | Legacy signature type | [TESTED] 5. Signature header form. |
| 80 | 16 | hdr | Reserved lead bytes | [TESTED] 16 zero bytes. Reserved area. |
| 96 | 4 | sig | Header magic and version | [TESTED] 8E AD E8 01. Identifies an RPM header structure. |
| 100 | 4 | hdr | Reserved header bytes | [TESTED] 4 zero bytes. Reserved prologue data. |
| 104 | 4 | len | Index count | [TESTED] 7. Number of 16-byte index records. |
| 108 | 4 | len | Store size | [TESTED] 180 bytes. Number of bytes in the data store. |
| 112 | 4 | hdr | Region trailer tag | [TESTED] 62. Numeric tag identifier. |
| 116 | 4 | hdr | Region trailer type | [TESTED] 7. Storage type code. |
| 120 | 4 | len | Region trailer offset | [TESTED] Byte 164. Offset relative to the data store. |
| 124 | 4 | len | Region trailer count | [TESTED] 16. Count of items in this value. |
| 128 | 4 | hdr | Header SHA-1 tag | [TESTED] 269. Numeric tag identifier. |
| 132 | 4 | hdr | Header SHA-1 type | [TESTED] 6. Storage type code. |
| 136 | 4 | len | Header SHA-1 offset | [TESTED] Byte 0. Offset relative to the data store. |
| 140 | 4 | len | Header SHA-1 count | [TESTED] 1. Count of items in this value. |
| 144 | 4 | hdr | Header SHA-256 tag | [TESTED] 273. Numeric tag identifier. |
| 148 | 4 | hdr | Header SHA-256 type | [TESTED] 6. Storage type code. |
| 152 | 4 | len | Header SHA-256 offset | [TESTED] Byte 41. Offset relative to the data store. |
| 156 | 4 | len | Header SHA-256 count | [TESTED] 1. Count of items in this value. |
| 160 | 4 | hdr | Header and payload size tag | [TESTED] 1000. Numeric tag identifier. |
| 164 | 4 | hdr | Header and payload size type | [TESTED] 4. Storage type code. |
| 168 | 4 | len | Header and payload size offset | [TESTED] Byte 108. Offset relative to the data store. |
| 172 | 4 | len | Header and payload size count | [TESTED] 1. Count of items in this value. |
| 176 | 4 | hdr | Header and payload MD5 tag | [TESTED] 1004. Numeric tag identifier. |
| 180 | 4 | hdr | Header and payload MD5 type | [TESTED] 7. Storage type code. |
| 184 | 4 | len | Header and payload MD5 offset | [TESTED] Byte 112. Offset relative to the data store. |
| 188 | 4 | len | Header and payload MD5 count | [TESTED] 16. Count of items in this value. |
| 192 | 4 | hdr | Archive size tag | [TESTED] 1007. Numeric tag identifier. |
| 196 | 4 | hdr | Archive size type | [TESTED] 4. Storage type code. |
| 200 | 4 | len | Archive size offset | [TESTED] Byte 128. Offset relative to the data store. |
| 204 | 4 | len | Archive size count | [TESTED] 1. Count of items in this value. |
| 208 | 4 | hdr | Signing reserve tag | [TESTED] 1008. Numeric tag identifier. |
| 212 | 4 | hdr | Signing reserve type | [TESTED] 7. Storage type code. |
| 216 | 4 | len | Signing reserve offset | [TESTED] Byte 132. Offset relative to the data store. |
| 220 | 4 | len | Signing reserve count | [TESTED] 32. Count of items in this value. |
| 224 | 41 | chk | Header SHA-1 | [TESTED] 6df4399bdc23ef24eeed52f0d7bf4c3f7224625b. Value addressed by its header index record. |
| 265 | 65 | chk | Header SHA-256 | [TESTED] b7505ba36c7477092d515dbdbcb1ea691029440ea18bf8d535c45600ecde2ceb. Value addressed by its header index record. |
| 330 | 2 | gap | Value alignment | [TESTED] 2 zero bytes. Pads the data store before a value. |
| 332 | 4 | hdr | Header and payload size | [TESTED] 1638. Value addressed by its header index record. |
| 336 | 16 | chk | Header and payload MD5 | [TESTED] f7f95bf7a944510907627d67ddcfcce6. Value addressed by its header index record. |
| 352 | 4 | hdr | Archive size | [TESTED] 284. Value addressed by its header index record. |
| 356 | 32 | hdr | Signing reserve | [TESTED] 32 bytes. Value addressed by its header index record. |
| 388 | 16 | hdr | Region trailer | [TESTED] 16 bytes. Value addressed by its header index record. |
| 404 | 4 | gap | Signature alignment | [TESTED] 4 zero bytes. Aligns the main header to an eight-byte boundary. |
| 408 | 4 | sig | Header magic and version | [TESTED] 8E AD E8 01. Identifies an RPM header structure. |
| 412 | 4 | hdr | Reserved header bytes | [TESTED] 4 zero bytes. Reserved prologue data. |
| 416 | 4 | len | Index count | [TESTED] 51. Number of 16-byte index records. |
| 420 | 4 | len | Store size | [TESTED] 681 bytes. Number of bytes in the data store. |
| 424 | 4 | hdr | Region trailer tag | [TESTED] 63. Numeric tag identifier. |
| 428 | 4 | hdr | Region trailer type | [TESTED] 7. Storage type code. |
| 432 | 4 | len | Region trailer offset | [TESTED] Byte 665. Offset relative to the data store. |
| 436 | 4 | len | Region trailer count | [TESTED] 16. Count of items in this value. |
| 440 | 4 | hdr | Locales tag | [TESTED] 100. Numeric tag identifier. |
| 444 | 4 | hdr | Locales type | [TESTED] 8. Storage type code. |
| 448 | 4 | len | Locales offset | [TESTED] Byte 0. Offset relative to the data store. |
| 452 | 4 | len | Locales count | [TESTED] 1. Count of items in this value. |
| 456 | 4 | hdr | Name tag | [TESTED] 1000. Numeric tag identifier. |
| 460 | 4 | hdr | Name type | [TESTED] 6. Storage type code. |
| 464 | 4 | len | Name offset | [TESTED] Byte 2. Offset relative to the data store. |
| 468 | 4 | len | Name count | [TESTED] 1. Count of items in this value. |
| 472 | 4 | hdr | Version tag | [TESTED] 1001. Numeric tag identifier. |
| 476 | 4 | hdr | Version type | [TESTED] 6. Storage type code. |
| 480 | 4 | len | Version offset | [TESTED] Byte 15. Offset relative to the data store. |
| 484 | 4 | len | Version count | [TESTED] 1. Count of items in this value. |
| 488 | 4 | hdr | Release tag | [TESTED] 1002. Numeric tag identifier. |
| 492 | 4 | hdr | Release type | [TESTED] 6. Storage type code. |
| 496 | 4 | len | Release offset | [TESTED] Byte 17. Offset relative to the data store. |
| 500 | 4 | len | Release count | [TESTED] 1. Count of items in this value. |
| 504 | 4 | hdr | Summary tag | [TESTED] 1004. Numeric tag identifier. |
| 508 | 4 | hdr | Summary type | [TESTED] 9. Storage type code. |
| 512 | 4 | len | Summary offset | [TESTED] Byte 19. Offset relative to the data store. |
| 516 | 4 | len | Summary count | [TESTED] 1. Count of items in this value. |
| 520 | 4 | hdr | Description tag | [TESTED] 1005. Numeric tag identifier. |
| 524 | 4 | hdr | Description type | [TESTED] 9. Storage type code. |
| 528 | 4 | len | Description offset | [TESTED] Byte 40. Offset relative to the data store. |
| 532 | 4 | len | Description count | [TESTED] 1. Count of items in this value. |
| 536 | 4 | hdr | Build time tag | [TESTED] 1006. Numeric tag identifier. |
| 540 | 4 | hdr | Build time type | [TESTED] 4. Storage type code. |
| 544 | 4 | len | Build time offset | [TESTED] Byte 80. Offset relative to the data store. |
| 548 | 4 | len | Build time count | [TESTED] 1. Count of items in this value. |
| 552 | 4 | hdr | Build host tag | [TESTED] 1007. Numeric tag identifier. |
| 556 | 4 | hdr | Build host type | [TESTED] 6. Storage type code. |
| 560 | 4 | len | Build host offset | [TESTED] Byte 84. Offset relative to the data store. |
| 564 | 4 | len | Build host count | [TESTED] 1. Count of items in this value. |
| 568 | 4 | hdr | Installed size tag | [TESTED] 1009. Numeric tag identifier. |
| 572 | 4 | hdr | Installed size type | [TESTED] 4. Storage type code. |
| 576 | 4 | len | Installed size offset | [TESTED] Byte 100. Offset relative to the data store. |
| 580 | 4 | len | Installed size count | [TESTED] 1. Count of items in this value. |
| 584 | 4 | hdr | Licence tag | [TESTED] 1014. Numeric tag identifier. |
| 588 | 4 | hdr | Licence type | [TESTED] 6. Storage type code. |
| 592 | 4 | len | Licence offset | [TESTED] Byte 104. Offset relative to the data store. |
| 596 | 4 | len | Licence count | [TESTED] 1. Count of items in this value. |
| 600 | 4 | hdr | Group tag | [TESTED] 1016. Numeric tag identifier. |
| 604 | 4 | hdr | Group type | [TESTED] 9. Storage type code. |
| 608 | 4 | len | Group offset | [TESTED] Byte 112. Offset relative to the data store. |
| 612 | 4 | len | Group count | [TESTED] 1. Count of items in this value. |
| 616 | 4 | hdr | OS tag | [TESTED] 1021. Numeric tag identifier. |
| 620 | 4 | hdr | OS type | [TESTED] 6. Storage type code. |
| 624 | 4 | len | OS offset | [TESTED] Byte 124. Offset relative to the data store. |
| 628 | 4 | len | OS count | [TESTED] 1. Count of items in this value. |
| 632 | 4 | hdr | Architecture tag | [TESTED] 1022. Numeric tag identifier. |
| 636 | 4 | hdr | Architecture type | [TESTED] 6. Storage type code. |
| 640 | 4 | len | Architecture offset | [TESTED] Byte 130. Offset relative to the data store. |
| 644 | 4 | len | Architecture count | [TESTED] 1. Count of items in this value. |
| 648 | 4 | hdr | File sizes tag | [TESTED] 1028. Numeric tag identifier. |
| 652 | 4 | hdr | File sizes type | [TESTED] 4. Storage type code. |
| 656 | 4 | len | File sizes offset | [TESTED] Byte 140. Offset relative to the data store. |
| 660 | 4 | len | File sizes count | [TESTED] 1. Count of items in this value. |
| 664 | 4 | hdr | File modes tag | [TESTED] 1030. Numeric tag identifier. |
| 668 | 4 | hdr | File modes type | [TESTED] 3. Storage type code. |
| 672 | 4 | len | File modes offset | [TESTED] Byte 144. Offset relative to the data store. |
| 676 | 4 | len | File modes count | [TESTED] 1. Count of items in this value. |
| 680 | 4 | hdr | Special-file device IDs tag | [TESTED] 1033. Numeric tag identifier. |
| 684 | 4 | hdr | Special-file device IDs type | [TESTED] 3. Storage type code. |
| 688 | 4 | len | Special-file device IDs offset | [TESTED] Byte 146. Offset relative to the data store. |
| 692 | 4 | len | Special-file device IDs count | [TESTED] 1. Count of items in this value. |
| 696 | 4 | hdr | File timestamps tag | [TESTED] 1034. Numeric tag identifier. |
| 700 | 4 | hdr | File timestamps type | [TESTED] 4. Storage type code. |
| 704 | 4 | len | File timestamps offset | [TESTED] Byte 148. Offset relative to the data store. |
| 708 | 4 | len | File timestamps count | [TESTED] 1. Count of items in this value. |
| 712 | 4 | hdr | File SHA-256 tag | [TESTED] 1035. Numeric tag identifier. |
| 716 | 4 | hdr | File SHA-256 type | [TESTED] 8. Storage type code. |
| 720 | 4 | len | File SHA-256 offset | [TESTED] Byte 152. Offset relative to the data store. |
| 724 | 4 | len | File SHA-256 count | [TESTED] 1. Count of items in this value. |
| 728 | 4 | hdr | File link targets tag | [TESTED] 1036. Numeric tag identifier. |
| 732 | 4 | hdr | File link targets type | [TESTED] 8. Storage type code. |
| 736 | 4 | len | File link targets offset | [TESTED] Byte 217. Offset relative to the data store. |
| 740 | 4 | len | File link targets count | [TESTED] 1. Count of items in this value. |
| 744 | 4 | hdr | File flags tag | [TESTED] 1037. Numeric tag identifier. |
| 748 | 4 | hdr | File flags type | [TESTED] 4. Storage type code. |
| 752 | 4 | len | File flags offset | [TESTED] Byte 220. Offset relative to the data store. |
| 756 | 4 | len | File flags count | [TESTED] 1. Count of items in this value. |
| 760 | 4 | hdr | File owners tag | [TESTED] 1039. Numeric tag identifier. |
| 764 | 4 | hdr | File owners type | [TESTED] 8. Storage type code. |
| 768 | 4 | len | File owners offset | [TESTED] Byte 224. Offset relative to the data store. |
| 772 | 4 | len | File owners count | [TESTED] 1. Count of items in this value. |
| 776 | 4 | hdr | File groups tag | [TESTED] 1040. Numeric tag identifier. |
| 780 | 4 | hdr | File groups type | [TESTED] 8. Storage type code. |
| 784 | 4 | len | File groups offset | [TESTED] Byte 229. Offset relative to the data store. |
| 788 | 4 | len | File groups count | [TESTED] 1. Count of items in this value. |
| 792 | 4 | hdr | Source RPM name tag | [TESTED] 1044. Numeric tag identifier. |
| 796 | 4 | hdr | Source RPM name type | [TESTED] 6. Storage type code. |
| 800 | 4 | len | Source RPM name offset | [TESTED] Byte 234. Offset relative to the data store. |
| 804 | 4 | len | Source RPM name count | [TESTED] 1. Count of items in this value. |
| 808 | 4 | hdr | File verify flags tag | [TESTED] 1045. Numeric tag identifier. |
| 812 | 4 | hdr | File verify flags type | [TESTED] 4. Storage type code. |
| 816 | 4 | len | File verify flags offset | [TESTED] Byte 260. Offset relative to the data store. |
| 820 | 4 | len | File verify flags count | [TESTED] 1. Count of items in this value. |
| 824 | 4 | hdr | Provides names tag | [TESTED] 1047. Numeric tag identifier. |
| 828 | 4 | hdr | Provides names type | [TESTED] 8. Storage type code. |
| 832 | 4 | len | Provides names offset | [TESTED] Byte 264. Offset relative to the data store. |
| 836 | 4 | len | Provides names count | [TESTED] 1. Count of items in this value. |
| 840 | 4 | hdr | Requires flags tag | [TESTED] 1048. Numeric tag identifier. |
| 844 | 4 | hdr | Requires flags type | [TESTED] 4. Storage type code. |
| 848 | 4 | len | Requires flags offset | [TESTED] Byte 280. Offset relative to the data store. |
| 852 | 4 | len | Requires flags count | [TESTED] 3. Count of items in this value. |
| 856 | 4 | hdr | Requires names tag | [TESTED] 1049. Numeric tag identifier. |
| 860 | 4 | hdr | Requires names type | [TESTED] 8. Storage type code. |
| 864 | 4 | len | Requires names offset | [TESTED] Byte 292. Offset relative to the data store. |
| 868 | 4 | len | Requires names count | [TESTED] 3. Count of items in this value. |
| 872 | 4 | hdr | Requires versions tag | [TESTED] 1050. Numeric tag identifier. |
| 876 | 4 | hdr | Requires versions type | [TESTED] 8. Storage type code. |
| 880 | 4 | len | Requires versions offset | [TESTED] Byte 371. Offset relative to the data store. |
| 884 | 4 | len | Requires versions count | [TESTED] 3. Count of items in this value. |
| 888 | 4 | hdr | RPM version tag | [TESTED] 1064. Numeric tag identifier. |
| 892 | 4 | hdr | RPM version type | [TESTED] 6. Storage type code. |
| 896 | 4 | len | RPM version offset | [TESTED] Byte 393. Offset relative to the data store. |
| 900 | 4 | len | RPM version count | [TESTED] 1. Count of items in this value. |
| 904 | 4 | hdr | Hardlink device IDs tag | [TESTED] 1095. Numeric tag identifier. |
| 908 | 4 | hdr | Hardlink device IDs type | [TESTED] 4. Storage type code. |
| 912 | 4 | len | Hardlink device IDs offset | [TESTED] Byte 400. Offset relative to the data store. |
| 916 | 4 | len | Hardlink device IDs count | [TESTED] 1. Count of items in this value. |
| 920 | 4 | hdr | File inode numbers tag | [TESTED] 1096. Numeric tag identifier. |
| 924 | 4 | hdr | File inode numbers type | [TESTED] 4. Storage type code. |
| 928 | 4 | len | File inode numbers offset | [TESTED] Byte 404. Offset relative to the data store. |
| 932 | 4 | len | File inode numbers count | [TESTED] 1. Count of items in this value. |
| 936 | 4 | hdr | File languages tag | [TESTED] 1097. Numeric tag identifier. |
| 940 | 4 | hdr | File languages type | [TESTED] 8. Storage type code. |
| 944 | 4 | len | File languages offset | [TESTED] Byte 408. Offset relative to the data store. |
| 948 | 4 | len | File languages count | [TESTED] 1. Count of items in this value. |
| 952 | 4 | hdr | Provides flags tag | [TESTED] 1112. Numeric tag identifier. |
| 956 | 4 | hdr | Provides flags type | [TESTED] 4. Storage type code. |
| 960 | 4 | len | Provides flags offset | [TESTED] Byte 412. Offset relative to the data store. |
| 964 | 4 | len | Provides flags count | [TESTED] 1. Count of items in this value. |
| 968 | 4 | hdr | Provides versions tag | [TESTED] 1113. Numeric tag identifier. |
| 972 | 4 | hdr | Provides versions type | [TESTED] 8. Storage type code. |
| 976 | 4 | len | Provides versions offset | [TESTED] Byte 416. Offset relative to the data store. |
| 980 | 4 | len | Provides versions count | [TESTED] 1. Count of items in this value. |
| 984 | 4 | hdr | Directory index tag | [TESTED] 1116. Numeric tag identifier. |
| 988 | 4 | hdr | Directory index type | [TESTED] 4. Storage type code. |
| 992 | 4 | len | Directory index offset | [TESTED] Byte 420. Offset relative to the data store. |
| 996 | 4 | len | Directory index count | [TESTED] 1. Count of items in this value. |
| 1000 | 4 | hdr | Base names tag | [TESTED] 1117. Numeric tag identifier. |
| 1004 | 4 | hdr | Base names type | [TESTED] 8. Storage type code. |
| 1008 | 4 | len | Base names offset | [TESTED] Byte 424. Offset relative to the data store. |
| 1012 | 4 | len | Base names count | [TESTED] 1. Count of items in this value. |
| 1016 | 4 | hdr | Directory names tag | [TESTED] 1118. Numeric tag identifier. |
| 1020 | 4 | hdr | Directory names type | [TESTED] 8. Storage type code. |
| 1024 | 4 | len | Directory names offset | [TESTED] Byte 433. Offset relative to the data store. |
| 1028 | 4 | len | Directory names count | [TESTED] 1. Count of items in this value. |
| 1032 | 4 | hdr | Compiler flags tag | [TESTED] 1122. Numeric tag identifier. |
| 1036 | 4 | hdr | Compiler flags type | [TESTED] 6. Storage type code. |
| 1040 | 4 | len | Compiler flags offset | [TESTED] Byte 458. Offset relative to the data store. |
| 1044 | 4 | len | Compiler flags count | [TESTED] 1. Count of items in this value. |
| 1048 | 4 | hdr | Payload format tag | [TESTED] 1124. Numeric tag identifier. |
| 1052 | 4 | hdr | Payload format type | [TESTED] 6. Storage type code. |
| 1056 | 4 | len | Payload format offset | [TESTED] Byte 465. Offset relative to the data store. |
| 1060 | 4 | len | Payload format count | [TESTED] 1. Count of items in this value. |
| 1064 | 4 | hdr | Payload compressor tag | [TESTED] 1125. Numeric tag identifier. |
| 1068 | 4 | hdr | Payload compressor type | [TESTED] 6. Storage type code. |
| 1072 | 4 | len | Payload compressor offset | [TESTED] Byte 470. Offset relative to the data store. |
| 1076 | 4 | len | Payload compressor count | [TESTED] 1. Count of items in this value. |
| 1080 | 4 | hdr | Payload compression level tag | [TESTED] 1126. Numeric tag identifier. |
| 1084 | 4 | hdr | Payload compression level type | [TESTED] 6. Storage type code. |
| 1088 | 4 | len | Payload compression level offset | [TESTED] Byte 475. Offset relative to the data store. |
| 1092 | 4 | len | Payload compression level count | [TESTED] 1. Count of items in this value. |
| 1096 | 4 | hdr | Platform tag | [TESTED] 1132. Numeric tag identifier. |
| 1100 | 4 | hdr | Platform type | [TESTED] 6. Storage type code. |
| 1104 | 4 | len | Platform offset | [TESTED] Byte 477. Offset relative to the data store. |
| 1108 | 4 | len | Platform count | [TESTED] 1. Count of items in this value. |
| 1112 | 4 | hdr | File colour tag | [TESTED] 1140. Numeric tag identifier. |
| 1116 | 4 | hdr | File colour type | [TESTED] 4. Storage type code. |
| 1120 | 4 | len | File colour offset | [TESTED] Byte 500. Offset relative to the data store. |
| 1124 | 4 | len | File colour count | [TESTED] 1. Count of items in this value. |
| 1128 | 4 | hdr | File class index tag | [TESTED] 1141. Numeric tag identifier. |
| 1132 | 4 | hdr | File class index type | [TESTED] 4. Storage type code. |
| 1136 | 4 | len | File class index offset | [TESTED] Byte 504. Offset relative to the data store. |
| 1140 | 4 | len | File class index count | [TESTED] 1. Count of items in this value. |
| 1144 | 4 | hdr | File class tag | [TESTED] 1142. Numeric tag identifier. |
| 1148 | 4 | hdr | File class type | [TESTED] 8. Storage type code. |
| 1152 | 4 | len | File class offset | [TESTED] Byte 508. Offset relative to the data store. |
| 1156 | 4 | len | File class count | [TESTED] 1. Count of items in this value. |
| 1160 | 4 | hdr | File digest algorithm tag | [TESTED] 5011. Numeric tag identifier. |
| 1164 | 4 | hdr | File digest algorithm type | [TESTED] 4. Storage type code. |
| 1168 | 4 | len | File digest algorithm offset | [TESTED] Byte 520. Offset relative to the data store. |
| 1172 | 4 | len | File digest algorithm count | [TESTED] 1. Count of items in this value. |
| 1176 | 4 | hdr | Encoding tag | [TESTED] 5062. Numeric tag identifier. |
| 1180 | 4 | hdr | Encoding type | [TESTED] 6. Storage type code. |
| 1184 | 4 | len | Encoding offset | [TESTED] Byte 524. Offset relative to the data store. |
| 1188 | 4 | len | Encoding count | [TESTED] 1. Count of items in this value. |
| 1192 | 4 | hdr | Stored payload SHA-256 tag | [TESTED] 5092. Numeric tag identifier. |
| 1196 | 4 | hdr | Stored payload SHA-256 type | [TESTED] 8. Storage type code. |
| 1200 | 4 | len | Stored payload SHA-256 offset | [TESTED] Byte 530. Offset relative to the data store. |
| 1204 | 4 | len | Stored payload SHA-256 count | [TESTED] 1. Count of items in this value. |
| 1208 | 4 | hdr | Payload digest algorithm tag | [TESTED] 5093. Numeric tag identifier. |
| 1212 | 4 | hdr | Payload digest algorithm type | [TESTED] 4. Storage type code. |
| 1216 | 4 | len | Payload digest algorithm offset | [TESTED] Byte 596. Offset relative to the data store. |
| 1220 | 4 | len | Payload digest algorithm count | [TESTED] 1. Count of items in this value. |
| 1224 | 4 | hdr | Decoded payload SHA-256 tag | [TESTED] 5097. Numeric tag identifier. |
| 1228 | 4 | hdr | Decoded payload SHA-256 type | [TESTED] 8. Storage type code. |
| 1232 | 4 | len | Decoded payload SHA-256 offset | [TESTED] Byte 600. Offset relative to the data store. |
| 1236 | 4 | len | Decoded payload SHA-256 count | [TESTED] 1. Count of items in this value. |
| 1240 | 2 | hdr | Locales | [TESTED] C. Value addressed by its header index record. |
| 1242 | 13 | hdr | Name | [TESTED] codex-sample. Value addressed by its header index record. |
| 1255 | 2 | hdr | Version | [TESTED] 1. Value addressed by its header index record. |
| 1257 | 2 | hdr | Release | [TESTED] 1. Value addressed by its header index record. |
| 1259 | 21 | hdr | Summary | [TESTED] File anatomy fixture. Value addressed by its header index record. |
| 1280 | 38 | hdr | Description | [TESTED] One text file for the sample package. Value addressed by its header index record. |
| 1318 | 2 | gap | Value alignment | [TESTED] 2 zero bytes. Pads the data store before a value. |
| 1320 | 4 | hdr | Build time | [TESTED] 1700000000. Value addressed by its header index record. |
| 1324 | 15 | hdr | Build host | [TESTED] sample.invalid. Value addressed by its header index record. |
| 1339 | 1 | gap | Value alignment | [TESTED] 1 zero byte. Pads the data store before a value. |
| 1340 | 4 | hdr | Installed size | [TESTED] 13. Value addressed by its header index record. |
| 1344 | 8 | hdr | Licence | [TESTED] CC0-1.0. Value addressed by its header index record. |
| 1352 | 12 | hdr | Group | [TESTED] Unspecified. Value addressed by its header index record. |
| 1364 | 6 | hdr | OS | [TESTED] linux. Value addressed by its header index record. |
| 1370 | 7 | hdr | Architecture | [TESTED] noarch. Value addressed by its header index record. |
| 1377 | 3 | gap | Value alignment | [TESTED] 3 zero bytes. Pads the data store before a value. |
| 1380 | 4 | hdr | File sizes | [TESTED] 13. Value addressed by its header index record. |
| 1384 | 2 | hdr | File modes | [TESTED] 33188. Value addressed by its header index record. |
| 1386 | 2 | hdr | Special-file device IDs | [TESTED] 0. Value addressed by its header index record. |
| 1388 | 4 | hdr | File timestamps | [TESTED] 1700000000. Value addressed by its header index record. |
| 1392 | 65 | chk | File SHA-256 | [TESTED] 3af82d0f55aa92d90bd3f7584466765d17a3cb09b2133f83dde526a066a45ab2. Value addressed by its header index record. |
| 1457 | 1 | hdr | File link targets | [TESTED] Empty string. Value addressed by its header index record. |
| 1458 | 2 | gap | Value alignment | [TESTED] 2 zero bytes. Pads the data store before a value. |
| 1460 | 4 | hdr | File flags | [TESTED] 0. Value addressed by its header index record. |
| 1464 | 5 | hdr | File owners | [TESTED] root. Value addressed by its header index record. |
| 1469 | 5 | hdr | File groups | [TESTED] root. Value addressed by its header index record. |
| 1474 | 25 | hdr | Source RPM name | [TESTED] codex-sample-1-1.src.rpm. Value addressed by its header index record. |
| 1499 | 1 | gap | Value alignment | [TESTED] 1 zero byte. Pads the data store before a value. |
| 1500 | 4 | hdr | File verify flags | [TESTED] 4294967295. Value addressed by its header index record. |
| 1504 | 13 | hdr | Provides names | [TESTED] codex-sample. Value addressed by its header index record. |
| 1517 | 3 | gap | Value alignment | [TESTED] 3 zero bytes. Pads the data store before a value. |
| 1520 | 12 | hdr | Requires flags | [TESTED] 16777226, 16777226, 16777226. Value addressed by its header index record. |
| 1532 | 79 | hdr | Requires names | [TESTED] rpmlib(CompressedFileNames), rpmlib(FileDigests), rpmlib(PayloadFilesHavePrefix). Value addressed by its header index record. |
| 1611 | 22 | hdr | Requires versions | [TESTED] 3.0.4-1, 4.6.0-1, 4.0-1. Value addressed by its header index record. |
| 1633 | 7 | hdr | RPM version | [TESTED] 4.20.1. Value addressed by its header index record. |
| 1640 | 4 | hdr | Hardlink device IDs | [TESTED] 1. Value addressed by its header index record. |
| 1644 | 4 | hdr | File inode numbers | [TESTED] 1. Value addressed by its header index record. |
| 1648 | 1 | hdr | File languages | [TESTED] Empty string. Value addressed by its header index record. |
| 1649 | 3 | gap | Value alignment | [TESTED] 3 zero bytes. Pads the data store before a value. |
| 1652 | 4 | hdr | Provides flags | [TESTED] 8. Value addressed by its header index record. |
| 1656 | 4 | hdr | Provides versions | [TESTED] 1-1. Value addressed by its header index record. |
| 1660 | 4 | hdr | Directory index | [TESTED] 0. Value addressed by its header index record. |
| 1664 | 9 | hdr | Base names | [TESTED] note.txt. Value addressed by its header index record. |
| 1673 | 25 | hdr | Directory names | [TESTED] /usr/share/codex-sample/. Value addressed by its header index record. |
| 1698 | 7 | hdr | Compiler flags | [TESTED] -O2 -g. Value addressed by its header index record. |
| 1705 | 5 | hdr | Payload format | [TESTED] cpio. Value addressed by its header index record. |
| 1710 | 5 | hdr | Payload compressor | [TESTED] gzip. Value addressed by its header index record. |
| 1715 | 2 | hdr | Payload compression level | [TESTED] 9. Value addressed by its header index record. |
| 1717 | 20 | hdr | Platform | [TESTED] noarch-vendor-linux. Value addressed by its header index record. |
| 1737 | 3 | gap | Value alignment | [TESTED] 3 zero bytes. Pads the data store before a value. |
| 1740 | 4 | hdr | File colour | [TESTED] 0. Value addressed by its header index record. |
| 1744 | 4 | hdr | File class index | [TESTED] 0. Value addressed by its header index record. |
| 1748 | 11 | hdr | File class | [TESTED] ASCII text. Value addressed by its header index record. |
| 1759 | 1 | gap | Value alignment | [TESTED] 1 zero byte. Pads the data store before a value. |
| 1760 | 4 | hdr | File digest algorithm | [TESTED] 8. Value addressed by its header index record. |
| 1764 | 6 | hdr | Encoding | [TESTED] utf-8. Value addressed by its header index record. |
| 1770 | 65 | chk | Stored payload SHA-256 | [TESTED] 4d08cf003c3fd55929d1b6c83e16a8d477a1abfb1efe56fe7bca9f490f6c0979. Value addressed by its header index record. |
| 1835 | 1 | gap | Value alignment | [TESTED] 1 zero byte. Pads the data store before a value. |
| 1836 | 4 | hdr | Payload digest algorithm | [TESTED] 8. Value addressed by its header index record. |
| 1840 | 65 | chk | Decoded payload SHA-256 | [TESTED] 567b1e5aa45ceb6640df6eef8bda23de46f8f51099a71d89d0bf64c0a252e515. Value addressed by its header index record. |
| 1905 | 16 | hdr | Region trailer | [TESTED] 16 bytes. Value addressed by its header index record. |
| 1921 | 2 | sig | Gzip magic | [TESTED] 1F 8B. Begins the compressed cpio stream. |
| 1923 | 1 | hdr | Compression method | [TESTED] 8 (DEFLATE). Gzip compression method. |
| 1924 | 1 | hdr | Gzip flags | [TESTED] 0x00. No optional fields are present. |
| 1925 | 4 | hdr | Gzip time | [TESTED] 0. Timestamp omitted. |
| 1929 | 1 | hdr | Gzip extra flags | [TESTED] 2. Maximum compression setting. |
| 1930 | 1 | hdr | Gzip OS | [TESTED] 3 (Unix). Originating OS code. |
| 1931 | 107 | dat | DEFLATE stream | [TESTED] Compressed cpio. The bit-coded stream stays together. |
| 2038 | 4 | chk | Gzip CRC-32 | [TESTED] 9b633bbe. CRC of the decoded cpio bytes. |
| 2042 | 4 | len | Gzip decoded size | [TESTED] 284. Decoded size modulo 2³². |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Recognise the RPM lead and read its historical package name.
2. [TESTED] Use the signature index to locate the main-header digests and the combined header and payload MD5.
3. [TESTED] Find the stored and decoded payload digests in the main header. The file list contains one plain text file.
4. [TESTED] Decode the gzip stream to get a newc archive and recompute its CRC.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] This map follows RPM v4. Other RPM versions revise regions, tags and verification rules.
- [TESTED] This sample uses gzip and a `newc` cpio payload. The archive is kept inside a single DEFLATE region in the byte map.
- [SOURCE 2] A digest detects changed bytes. An RPM signature can authenticate a package when a trusted key verifies it. [TESTED] This fixture contains digests but no signing key or public-key signature.

## Questions and answers

**What identifies the lead?** [SOURCE 1] The first four bytes are `ED AB EE DB`. The fixed lead takes 96 bytes.

**What does a header index record store?** [SOURCE 1] The tag, storage type, offset in the header's data store and item count.

**Why are there two headers?** [SOURCE 1] The signature header stores integrity information. The main header describes the package and its files.

**What does this fixture hash?** [TESTED] It has SHA-1 and SHA-256 over the main header, MD5 over the main header and stored payload, SHA-256 tags for the stored and decoded payload, and SHA-256 for the file contents.

**What checks the gzip stream?** [SOURCE 3] Its trailer gives CRC-32 of the decoded bytes and decoded size modulo 2³². [TESTED] The checker recomputes both.

**What happens when the checker opens the package?** [TESTED] It verifies metadata and extracts a stream for inspection. It does not install the package or execute anything from it.

## Web references

- [SOURCE 1] [RPM version 4 file format](https://rpm.org/docs/6.0.x/manual/format_v4.html)
- [SOURCE 2] [RPM signatures and digests](https://rpm.org/docs/4.20.x/manual/signatures_digests.html) and [RPM tags](https://rpm.org/docs/4.20.x/manual/tags.html)
- [SOURCE 3] [RFC 1952, gzip format](https://www.rfc-editor.org/rfc/rfc1952)
- [SOURCE 4] [Apache Tika media type definitions](https://raw.githubusercontent.com/apache/tika/main/tika-core/src/main/resources/org/apache/tika/mime/tika-mimetypes.xml)
