#!/usr/bin/env python3
"""Comprueba los PNG del LiveArea de PS Vita.

El instalador de la Vita rechaza con 0x8010113D cualquier imagen que no sea
PNG de 8 bits indexado sin transparencia (sin chunk tRNS). Uso:
  check-livearea.py [raiz_del_repo]
"""
import pathlib
import struct
import sys

ASSETS = {
    "sce_sys/icon0.png": (128, 128),
    "sce_sys/pic0.png": (960, 544),
    "sce_sys/livearea/contents/bg0.png": (840, 500),
    "sce_sys/livearea/contents/startup.png": (280, 158),
}


def chunks(data: bytes):
    i = 8
    while i < len(data):
        ln, = struct.unpack(">I", data[i:i + 4])
        yield data[i + 4:i + 8].decode("latin1"), data[i + 8:i + 8 + ln]
        i += 12 + ln


def check(path: pathlib.Path, size) -> list[str]:
    errors = []
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return ["no es PNG"]
    seen = {}
    for t, body in chunks(data):
        seen.setdefault(t, body)
        if t == "IEND":
            break
    w, h, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", seen["IHDR"][:13])
    if (w, h) != size:
        errors.append(f"tamaño {w}x{h}, se esperaba {size[0]}x{size[1]}")
    if depth != 8:
        errors.append(f"profundidad {depth} bits, se requiere 8")
    if ctype != 3:
        errors.append(f"tipo de color {ctype}, se requiere paleta (3)")
    if "tRNS" in seen:
        errors.append("contiene transparencia (tRNS)")
    if interlace:
        errors.append("entrelazado, no permitido")
    return errors


def main() -> int:
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    failed = False
    for rel, size in ASSETS.items():
        errs = check(root / rel, size)
        print(("FALLO " if errs else "OK    ") + rel + ("" if not errs else ": " + "; ".join(errs)))
        failed |= bool(errs)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
