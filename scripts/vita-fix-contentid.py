#!/usr/bin/env python3
"""Rellena CONTENT_ID en sce_sys/param.sfo de un VPK de PS Vita.

vita_create_vpk deja CONTENT_ID vacío; el instalador de la Vita espera
"UP0001-<TITLE_ID>_00-<16 caracteres>". Reescribe el VPK en sitio sin
entradas de directorio. Uso: vita-fix-contentid.py <fichero.vpk>
"""
import io
import struct
import sys
import zipfile

CONTENT_ID_SUFFIX = b"PVZPORTABLE00000"  # 16 caracteres: el CONTENT_ID completo debe medir 36
TITLE_ID = b"PVZG00001"


def patch_sfo(data: bytes) -> bytes:
    d = bytearray(data)
    _, _, keyoff, dataoff, count = struct.unpack("<4sIIII", bytes(d[:20]))
    value = b"UP0001-" + TITLE_ID + b"_00-" + CONTENT_ID_SUFFIX
    if len(value) != 36:
        raise SystemExit(f"CONTENT_ID debe medir 36 caracteres, mide {len(value)}")
    for i in range(count):
        base = 20 + i * 16
        k, fmt, ln, mx, off = struct.unpack("<HHIII", bytes(d[base:base + 16]))
        key = bytes(d[keyoff + k:d.index(b"\0", keyoff + k)])
        if key == b"CONTENT_ID":
            if len(value) > mx:
                raise SystemExit("CONTENT_ID no cabe en param.sfo")
            d[dataoff + off:dataoff + off + mx] = value.ljust(mx, b"\0")
            d[base:base + 16] = struct.pack("<HHIII", k, fmt, len(value) + 1, mx, off)
            return bytes(d)
    raise SystemExit("param.sfo no contiene CONTENT_ID")


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    path = sys.argv[1]
    with zipfile.ZipFile(path) as zin:
        entries = [(i, zin.read(i.filename)) for i in zin.infolist() if not i.filename.endswith("/")]
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zout:
        for info, data in entries:
            if info.filename == "sce_sys/param.sfo":
                data = patch_sfo(data)
            zout.writestr(info.filename, data)
    with open(path, "wb") as f:
        f.write(buf.getvalue())
    print("CONTENT_ID parcheado en", path)


if __name__ == "__main__":
    main()
