# Notas técnicas de la PS3, PSL1GHT y la compilación

## Esta PS3
- PS3 Slim, firmware 4.92, **HEN 3.4.0 activado a mano en cada arranque**, webMAN MOD en `192.168.1.13` (la IP cambia; verificarla).
- **Video**: `videoGetState` y `videoConfigure` dan 0 (1080p), pero los cambios de
  cuadro (`flip`) **nunca terminan**. No se puede dibujar nada. La app no debe
  esperar flips. Aun así hay que inicializar el video (`init_screen`): sin eso la
  PS3 cerraba la app a los ~20 s (hipótesis sin confirmar).
- El menú del botón PS no se ve; la app se cierra sola a los 2 minutos.
- Todo el diagnóstico va por log: `/dev_hdd0/tmp/g923_log.txt`.
- Si queda pantalla negra después de una prueba de video: apagar y volver a encender; se recuperó siempre.
- Error `80010017` al abrir: había una versión vieja instalada; desinstalar y reinstalar.

## PSL1GHT (lo que costó descubrir)
- `include $(PSL1GHT)/ppu_rules` (no `host/ppu.mk`).
- `CFLAGS` debe incluir `$(MACHDEP) $(INCLUDES) $(LIBPSL1GHT_INC)` y `LIBPATHS := $(LIBPSL1GHT_LIB)`.
- Cargar `sysModuleLoad(SYSMODULE_USB)` antes de `usbInit`.
- El wrapper libusb fija el nombre del driver en `"desc"`: dos `usbRegisterExtraLdd` dan `0x80110006` (ya registrado). Solución: **un solo** conjunto de funciones con `usbRegisterExtraLdd2(ops, vid, pid_min, pid_max)`, y decidir por PID adentro (`C26D` despierta, `C26E` lee).
- `usbAllocateMemory(void**, size)` escribe un puntero de 32 bits en la mitad alta de una variable de 64: leer a `u64` y desplazar (`usb_alloc` en `main.c`).
- Los callbacks USB corren en un hilo de la librería: si fallan, mueren en silencio.
- Control virtual: `ioPadLddRegisterController`, `ioPadLddGetPortNo`, `ioPadLddDataInsert`, `ioPadLddUnregisterController`. PS3xPAD además usa los syscalls 574 (registrar con capacidades) y 573 (modo de inserción de datos hacia los juegos); **esta app todavía no los usa**.

## Compilación en GitHub Actions
- `build.yml` (ubuntu-24.04): arma el toolchain `ps3dev` (~10 min), luego `make pkg STAGE=3` y `STAGE=4`, y sube `g923-initializer-pkg`. Instalar el `.pkg` que **no** dice `gnpdrm`.
- `plugin.yml` (ubuntu-26.04): arma el toolchain **PS3DK** (GCC 16, ~25-30 min la primera vez; después usa caché) y compila `plugin/`. Sube `g923-plugin-test`.
  - `sourceware.org` devuelve 403 a los runners: binutils se arma desde el tarball de GNU y se mete en un repo git local; se omite el paso de `gdb`.
  - Se aplica a `scripts/bootstrap.sh` un parche del URL de newlib; hay que repetirlo en el paso final para que la versión del SDK en caché ("+dirty") coincida.
- Desde la sesión de Claude no se pueden bajar los artefactos: los baja el usuario desde la página de la corrida.

## Para retomar
1. Leer `docs/ESTADO.md`.
2. Si hay un log nuevo: `python3 scripts/analizar_log.py log.txt`.
3. Si hay un `.sprx` nuevo: `python3 scripts/inspeccionar_self.py nuevo.sprx referencia.sprx`.
