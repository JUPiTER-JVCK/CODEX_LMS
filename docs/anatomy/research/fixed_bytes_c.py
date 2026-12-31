"""Frozen Wave C sample bytes so checkers never depend on encoder library versions."""

ASN1_DER = bytes.fromhex("30 13 02 01 2a 01 01 ff 04 05 43 4f 44 45 58 0c 02 48 69 05 00")  # 21 B
PROTOBUF = bytes.fromhex("08 96 01 12 05 43 4f 44 45 58 18 01")  # 12 B
BSON = bytes.fromhex("1f 00 00 00 10 61 00 2a 00 00 00 02 68 69 00 06 00 00 00 43 4f 44 45 58 00 08 6f 6b 00 01 00")  # 31 B
MSGPACK = bytes.fromhex("83 a1 61 2a a2 6f 6b c3 a1 73 a2 68 69")  # 13 B
BENCODE = bytes.fromhex("64 31 3a 61 69 34 32 65 31 3a 6c 6c 69 31 65 69 32 65 65 31 3a 73 35 3a 43 4f 44 45 58 65")  # 30 B
BPLIST = bytes.fromhex(
    "62 70 6c 69 73 74 30 30 d3 01 02 03 04 05 06 56 61 63 74 69 76 65 55 63 6f 75 6e 74 54 6e 61 6d"
    "65 09 10 2a 55 43 4f 44 45 58 08 0f 16 1c 21 22 24 00 00 00 00 00 00 01 01 00 00 00 00 00 00 00"
    "07 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 2a"
)  # 81 B
PICKLE = bytes.fromhex("80 04 95 14 00 00 00 00 00 00 00 7d 94 28 8c 01 61 94 4b 01 8c 01 62 94 8c 02 68 69 94 75 2e")  # 31 B
# Deterministic throwaway Ed25519 key derived from the 32-byte ASCII seed:
# b"CODEX SAMPLE KEY - DO NOT USE IT". NEVER use this key for anything.
OPENSSH_KEY = bytes.fromhex(
    "6f 70 65 6e 73 73 68 2d 6b 65 79 2d 76 31 00 00 00 00 04 6e 6f 6e 65 00 00 00 04 6e 6f 6e 65 00"
    "00 00 00 00 00 00 01 00 00 00 33 00 00 00 0b 73 73 68 2d 65 64 32 35 35 31 39 00 00 00 20 66 bb"
    "f8 dc 5f 2a 82 b4 97 ce 60 22 ee d5 60 6a 0d d8 4c aa ec 7a 13 0c eb 00 04 e5 b4 eb 81 e1 00 00"
    "00 a0 12 34 56 78 12 34 56 78 00 00 00 0b 73 73 68 2d 65 64 32 35 35 31 39 00 00 00 20 66 bb f8"
    "dc 5f 2a 82 b4 97 ce 60 22 ee d5 60 6a 0d d8 4c aa ec 7a 13 0c eb 00 04 e5 b4 eb 81 e1 00 00 00"
    "40 43 4f 44 45 58 20 53 41 4d 50 4c 45 20 4b 45 59 20 2d 20 44 4f 20 4e 4f 54 20 55 53 45 20 49"
    "54 66 bb f8 dc 5f 2a 82 b4 97 ce 60 22 ee d5 60 6a 0d d8 4c aa ec 7a 13 0c eb 00 04 e5 b4 eb 81"
    "e1 00 00 00 17 63 6f 64 65 78 2d 73 61 6d 70 6c 65 2d 64 6f 2d 6e 6f 74 2d 75 73 65 01 02 03 04"
    "05 06"
)  # 258 B
