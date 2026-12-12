# G923 en PS3 (sin adaptador)

Proyecto para hacer que un **Logitech G923 Racing Wheel (versión Xbox One/PC)**
funcione directo en una **PS3 Slim con HEN** (firmware 4.92, HEN 3.4.0 activado
a mano en cada arranque, webMAN MOD), sin Raspberry Pi ni adaptadores
comerciales. Juegos objetivo: Gran Turismo 6, F1 2013/2014, GRID 2 y un juego de
rally.

> Regla del proyecto: se resuelve desde la propia PS3. Si no se puede, se cierra.

## Estado en una tabla

| Paso | Estado |
|---|---|
| Despertar el volante desde la PS3 (`C26D` -> `C26E`) | **Funciona** |
| Leer giro, pedales, cruceta y botones en tiempo real | **Funciona** (~158 reportes/s) |
| Control virtual en la PS3 que sigue al volante (solo mientras la app está abierta) | **Funciona** (etapa 4) |
| Que los juegos vean ese control | **Bloqueado**: hace falta un plugin en segundo plano |
| Plugin en segundo plano (`.sprx`) | Compila con herramientas libres, pero la PS3 **no lo ejecutó** (firma "fake") |
| Fuerza (force feedback) | No empezado |

Detalle, evidencias y próximos pasos: [`docs/ESTADO.md`](docs/ESTADO.md).

## Cómo está organizado

```
source/main.c           App de la PS3 (etapas 3 y 4): despierta, lee y crea el control virtual
source/rsxutil.c        Solo inicializa el video (en esta PS3 no se puede dibujar)
plugin/                 Plugin de prueba (.sprx) hecho con PS3DK
tests/videotest/        Prueba de video usada para diagnosticar (ya no hace falta)
scripts/                Herramientas para entender los logs y las firmas
docs/                   Todo lo aprendido (protocolo, notas de la PS3, firma de plugins)
.github/workflows/      build.yml (compila los PKG) y plugin.yml (compila el plugin)
```

## Cómo se usa (resumen)

1. En GitHub > Actions, abrir la última corrida verde de **Build PKG** y bajar el
   artefacto `g923-initializer-pkg`. Instalar `G923Init4.pkg` (el que **no** dice `gnpdrm`)
   con HEN activado.
2. Abrir la app con el volante enchufado, mover todo durante 2 minutos (se
   cierra sola; el botón PS no se ve en esta PS3).
3. Copiar `/dev_hdd0/tmp/g923_log.txt` a la PC y resumirlo:

```
python3 scripts/analizar_log.py g923_log.txt
```

## Scripts

| Script | Para qué |
|---|---|
| `scripts/analizar_log.py log.txt` | Resume un log de la app: arranque, rangos de giro y pedales, botones vistos, control virtual |
| `scripts/inspeccionar_self.py a.sprx [b.sprx]` | Muestra (y compara) los datos de firma de un plugin; sirve para ver por qué no carga |

Ambos usan solo la biblioteca estándar de Python 3.

## Documentación

- [`docs/ESTADO.md`](docs/ESTADO.md): qué se probó, qué dio cada prueba, decisiones y próximos pasos.
- [`docs/PROTOCOLO_G923.md`](docs/PROTOCOLO_G923.md): comando de despertar, formato del reporte, mapa de botones y cómo se traduce a un control de PS3.
- [`docs/PS3_NOTAS.md`](docs/PS3_NOTAS.md): particularidades de PSL1GHT, de esta PS3 y de la compilación en GitHub.
- [`docs/PLUGIN_FIRMA.md`](docs/PLUGIN_FIRMA.md): cómo probar el plugin y cómo firmarlo.

## Límites de lo hecho

- No se usó el SDK filtrado de Sony ni claves bajadas de internet.
- La app no puede mostrar nada en pantalla en esta PS3 (los cambios de cuadro
  de video nunca terminan); todo se ve por el log.
- Aunque lleguemos a que los juegos vean el volante, sería **como un control
  común**: giro en 256 pasos y sin fuerza.
