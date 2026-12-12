#!/usr/bin/env python3
"""Muestra los datos de firma de un .sprx/.self de PS3 y compara con otro.

Uso:
  python3 scripts/inspeccionar_self.py archivo.sprx
  python3 scripts/inspeccionar_self.py mio.sprx referencia.sprx   # compara

Sirve para ver por qué un plugin no carga: un plugin firmado "fake" tiene
revisión de clave 0x8000; uno que carga en un HEN con firma normal tiene 0x001C
(o 0x000A, según con qué se firmó). Solo usa la biblioteca estándar.
"""
import struct
import sys

TIPOS = {1: "LV0", 2: "LV1", 3: "LV2", 4: "APP", 5: "ISO", 6: "LDR", 8: "NPDRM"}


def leer(ruta):
    d = open(ruta, "rb").read()
    if d[:4] == b"\x7fELF":
        e_type = struct.unpack(">H", d[16:18])[0]
        return {"archivo": ruta, "tamaño": len(d),
                "formato": f"ELF sin firmar (e_type=0x{e_type:04x}; "
                           f"0xFFA4 = módulo PRX de PS3)"}
    if d[:4] != b"SCE\0":
        return {"archivo": ruta, "tamaño": len(d), "formato": "desconocido"}
    _, ver, krev, cat, meta, hlen, dlen = struct.unpack(">4sIHHIQQ", d[:0x20])
    (_ht, app, _elf, _ph, _sh, _sec, scev, ctrl, ctrlsz) = struct.unpack(
        ">9Q", d[0x20:0x68])
    auth, vendor, stype, aver = struct.unpack(">QIIQ", d[app:app + 0x18])
    return {
        "archivo": ruta, "tamaño": len(d), "formato": "SELF/SPRX firmado",
        "revisión de clave": f"0x{krev:04x}" + (
            "  <- firma FAKE" if krev == 0x8000 else ""),
        "categoría": cat,
        "largo cabecera": f"0x{hlen:x}",
        "largo datos": f"0x{dlen:x}",
        "auth id": f"{auth:016x}",
        "vendor id": f"{vendor:08x}",
        "tipo de SELF": f"{stype} ({TIPOS.get(stype, '?')})",
        "versión app": f"{aver:016x}",
        "sceversion": d[scev:scev + 0x20].hex(),
        "control info": d[ctrl:ctrl + ctrlsz].hex()[:64] + "...",
    }


def main(rutas):
    infos = [leer(r) for r in rutas]
    claves = []
    for i in infos:
        for k in i:
            if k not in claves:
                claves.append(k)
    for k in claves:
        vals = [str(i.get(k, "-")) for i in infos]
        marca = "  <-- difiere" if len(infos) == 2 and vals[0] != vals[1] \
            and k not in ("archivo", "tamaño", "largo datos", "largo cabecera",
                          "control info", "sceversion") else ""
        print(f"{k:18}: " + "  |  ".join(vals) + marca)


if __name__ == "__main__":
    if not 2 <= len(sys.argv) <= 3:
        sys.exit(__doc__)
    main(sys.argv[1:])
