"""Produce a fabricated, nonidentifying PNG without external dependencies."""
import struct
import zlib
from pathlib import Path
import sys

def chunk(tag, payload):
    return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", zlib.crc32(tag + payload) & 0xffffffff)

def create(path):
    w = h = 224
    rows = bytearray()
    for y in range(h):
        rows.append(0)
        for x in range(w):
            if 48 <= x < 176 and 48 <= y < 176:
                color = (190, 84, 36)
            else:
                color = (210, 218, 228) if (x//24+y//24)%2 else (50, 68, 84)
            rows.extend(color)
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR", struct.pack(">2I5B",w,h,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(rows))+chunk(b"IEND",b""))

if __name__ == "__main__":
    create(Path(sys.argv[1]))
