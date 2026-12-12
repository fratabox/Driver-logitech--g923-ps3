# Plugin en segundo plano: prueba y firma

## Por qué hace falta
Los juegos solo ven controles que pasan por la librería de pads del sistema. El
control virtual de la app existe únicamente mientras la app está abierta, y la
PS3 no corre un juego y una app a la vez. Un **plugin** (`.sprx`) cargado en el
sistema sí puede quedar vivo mientras corre el juego.

## El plugin de prueba (`plugin/`)
Hace una sola cosa al cargarse (`module_start`): deja rastros en `/dev_hdd0/tmp/`.
No toca USB ni controles.

| Rastro | Significa |
|---|---|
| Carpeta `g923_plugin_ejecutado` | El plugin se ejecutó |
| Archivo `g923_plugin_log.txt` | Se ejecutó y pudo escribir (incluye el código de `mkdir`) |
| Carpeta `g923_open_rc_<hex>` | Se ejecutó pero falló al abrir el log (el hex es el error) |
| Nada | No se ejecutó |

Compilación: workflow `plugin.yml` -> artefacto `g923-plugin-test` con
`g923_plugin_test.prx` (sin firmar), `.fake.sprx` y `.sprx`.

## Cómo probarlo sin instalar nada permanente
1. Copiar el `.sprx` a `/dev_hdd0/tmp/`.
2. Con HEN activado, abrir en el navegador: `http://<IP_PS3>/loadprx.ps3?prx=/dev_hdd0/tmp/<archivo>.sprx`
   (webMAN responde "slot: N / load prx: ..." aunque el plugin no cargue).
3. Ver `http://<IP_PS3>/dev_hdd0/tmp/` y buscar los rastros.
4. Un reinicio sin HEN deja todo limpio. `unloadprx.ps3?slot=N` lo descarga.

## Resultado hasta ahora
Con `g923_plugin_test.fake.sprx` (v1 y v2): **no apareció ningún rastro.**
Comparado con `xpad_game.sprx` de PS3xPAD (que sí carga en PS3) con
`scripts/inspeccionar_self.py`, todo coincide (auth id `1010000001000003`, vendor
`01000002`, tipo APP, versión) **menos la revisión de clave: `0x8000` (fake) contra `0x001C`**.
Causa probable (sin confirmar): el HEN rechaza la firma fake.

## Firmar de nuevo (pendiente)
Entrada: `g923_plugin_test.prx` (ELF sin firmar). Datos a reproducir:

- Tipo SELF 4 (APP), auth id `1010000001000003`, vendor `01000002`, versión de app `0001000000000000`.
- Firma **normal** (no fake), con compresión.
- Revisión de clave: probar **`1C`** (la del plugin que carga) y **`0A`** (muy usada para compatibilidad). Firmar las dos con nombres distintos (`_1c.sprx`, `_0a.sprx`).

Referencia de comando con `scetool` (no probado; el valor de `--self-fw-version` es de referencia):

```
scetool --sce-type=SELF --compress-data=TRUE --skip-sections=FALSE --key-revision=1C --self-auth-id=1010000001000003 --self-vendor-id=01000002 --self-type=APP --self-app-version=0001000000000000 --self-fw-version=0003005500000000 --encrypt g923_plugin_test.prx g923_plugin_test_1c.sprx
```

Notas:
- Firmar necesita claves de la consola que **este proyecto no incluye ni descarga**.
- Un instalador `install_ps3tools_4.8.1.exe` (sitio de terceros) no fue revisado: pasarlo por virustotal.com antes de usarlo.
- Un texto pegado desde otro asistente citó un repositorio "setsid/ps3-tools / Keysmith" y que PS3HEN exige la revisión `0x000A`; no se pudo verificar ni una cosa ni la otra.
- Después de firmar: `python3 scripts/inspeccionar_self.py nuevo.sprx xpad_game.sprx` debe mostrar revisión `0x001c` (o `0x000a`) y no `0x8000`.

## Si el plugin llegara a cargar
Pasos siguientes: (1) que el plugin registre el control virtual con la lectura USB de `main.c`, (2) syscalls 573/574 como PS3xPAD, (3) probar con GT6, (4) cargarlo solo con `boot_plugins.txt` (riesgo mayor: ver `docs/ESTADO.md`).
