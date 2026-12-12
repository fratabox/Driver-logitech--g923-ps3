#!/usr/bin/env python3
"""Resume un g923_log.txt (el que escribe la app en /dev_hdd0/tmp/g923_log.txt).

Uso:   python3 scripts/analizar_log.py g923_log.txt

Muestra de un vistazo: si el volante despertó, cuántos reportes llegaron,
rangos de giro y pedales, qué botones se vieron y si el control virtual
(etapa 4) recibió los valores. Solo usa la biblioteca estándar.
"""
import re
import sys

BOTONES = {
    0x000001: "X", 0x000002: "B", 0x000004: "A", 0x000008: "Y",
    0x000010: "leva derecha", 0x000020: "leva izquierda",
    0x000040: "menú (10)", 0x000080: "vista (9)",
    0x000100: "RSB (12)", 0x000200: "LSB (11)",
    0x040000: "+ (13)", 0x080000: "− (14)",
    0x100000: "rueda 15 (sin resolver)", 0x200000: "rueda 15 (sin resolver)",
    0x400000: "rueda 15 (sin resolver)",
}
HAT = {0: "arriba", 4: "abajo", 6: "derecha", 2: "izquierda",
       7: "arriba+derecha(?)", 1: "arriba+izquierda(?)", 8: "suelta"}

RE_REP = re.compile(
    r"t=\s*([\d.]+)\s+rep=\s*(\d+)\s+hat=\s*(\d+)\s+btn=([0-9a-fA-F]+)\s+"
    r"volante=\s*(\d+)\s+Y=\s*(\d+)\s+Z=\s*(\d+)\s+Rz=\s*(\d+)")
RE_PAD = re.compile(
    r"\[pad\] insertados=(\d+).*?D1=([0-9a-fA-F]+) D2=([0-9a-fA-F]+) "
    r"LX=(\d+) RY=(\d+) R2=(\d+) L2=(\d+)")


def main(ruta):
    with open(ruta, encoding="utf-8", errors="replace") as f:
        lineas = f.read().splitlines()
    txt = "\n".join(lineas)

    print(f"== {ruta}: {len(lineas)} líneas ==\n")
    etapa = re.search(r"ETAPA (\d+)", txt)
    version = re.search(r"G923 PS3 Initializer (v[\d.]+)", txt)
    print("Versión:", version.group(1) if version else "?",
          "| etapa:", etapa.group(1) if etapa else "?")

    def hay(patron):
        return re.search(patron, txt) is not None

    print("\n-- Arranque --")
    for nombre, patron in [
        ("Módulo USB cargado", r"sysModuleLoad\(USB\) = 0x0"),
        ("usbInit OK", r"usbInit\(\) = 0"),
        ("Drivers registrados", r"registrar C26D\.\.C26E.*= 0 "),
        ("Comando de despertar enviado", r"comando enviado: result=0"),
        ("Volante reapareció como C26E", r"\[hid\] attach"),
        ("Empezó a leer reportes", r"empiezo a leer"),
    ]:
        print(f"  [{'OK' if hay(patron) else '--'}] {nombre}")
    m = re.search(r"ioPadLddRegisterController\(\) = (-?\d+)", txt)
    if m:
        print(f"  [{'OK' if int(m.group(1)) >= 0 else 'FALLO'}] "
              f"control virtual registrado (rc={m.group(1)})")
    m = re.search(r"puerto del pad virtual = (\d+)", txt)
    if m:
        print("  puerto del control virtual:", m.group(1))

    reps = [tuple(int(x) if i != 2 else int(x, 16) for i, x in
                  enumerate(m.groups()[1:])) + (float(m.group(1)),)
            for m in map(RE_REP.search, lineas) if m]
    print("\n-- Reportes del volante --")
    if not reps:
        print("  No hay líneas de datos (el volante no llegó a mandar reportes).")
    else:
        # reps: (rep, hat, btn, volante, Y, Z, Rz, t)
        total = max(r[0] for r in reps)
        print(f"  Reportes contados: {total} (líneas de cambio: {len(reps)})")
        v = [r[3] for r in reps]
        print(f"  Giro:  mín {min(v)}  máx {max(v)}  (centro ≈ 32608; "
              f"0 = un tope, 65535 = el otro)")
        for nombre, i, reposo in (("Acelerador (Y)", 4, "reposo ≈ 220-240"),
                                  ("Freno (Z)", 5, "reposo 255"),
                                  ("Embrague (Rz)", 6, "reposo 255")):
            vals = [r[i] for r in reps]
            print(f"  {nombre}: mín {min(vals)}  máx {max(vals)}  ({reposo})")
        hats = sorted({r[1] for r in reps})
        print("  Cruceta vista:", ", ".join(HAT.get(h, f"valor {h}") for h in hats))
        vistos = set()
        for r in reps:
            for bit, nombre in BOTONES.items():
                if r[2] & bit:
                    vistos.add(nombre)
            desconocidos = r[2] & ~sum(BOTONES)
            if desconocidos:
                vistos.add(f"bits sin nombre 0x{desconocidos:06x}")
        print("  Botones vistos:", ", ".join(sorted(vistos)) or "ninguno")
        faltan = sorted(set(BOTONES.values()) - vistos)
        if faltan:
            print("  Botones NO vistos:", ", ".join(faltan))

    pads = [tuple(int(x, 16) if i in (1, 2) else int(x) for i, x in
                  enumerate(m.groups())) for m in map(RE_PAD.search, lineas) if m]
    if pads:
        print("\n-- Control virtual (lectura de vuelta, una por segundo) --")
        lx = [p[3] for p in pads]
        print(f"  Muestras: {len(pads)} | LX (giro 0-255): mín {min(lx)} máx {max(lx)}")
        d1 = sorted({p[1] for p in pads}); d2 = sorted({p[2] for p in pads})
        print("  Botones D1 vistos:", ", ".join(f"0x{x:04x}" for x in d1))
        print("  Botones D2 vistos:", ", ".join(f"0x{x:04x}" for x in d2))
        if max(lx) - min(lx) < 20:
            print("  AVISO: LX casi no se movió; la PS3 quizá no recibe el giro.")
        print("  Nota: R2/L2 salen siempre 0 porque la lectura es de 8 bytes "
              "(sin presiones); usá D2 para ver L2/R2.")

    if hay(r"tiempo cumplido"):
        print("\nLa app se cerró sola (2 min), como está previsto.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
