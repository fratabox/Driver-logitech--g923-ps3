# Estado del proyecto

Última actualización: 2026-12-12.

## Resumen

La PS3 **sí puede** despertar y leer el G923, y crear un control virtual que lo
sigue. Lo que falta para jugar es que los juegos vean ese control, y eso depende
de un plugin en segundo plano que, por ahora, la PS3 no ejecuta.

## Cronología de pruebas

| Versión | Qué se probó | Resultado |
|---|---|---|
| Etapa 0-1 (colores en pantalla) | Pintar la pantalla para saber si la app corre | Pantalla negra; la app se cerraba a ~20 s. Los cambios de cuadro de video nunca terminan en esta PS3. |
| Pruebas de video | `tests/videotest`, dibujar con CPU y con GPU | Se cuelgan en `waitflip`; hubo que reiniciar. Se dejó de dibujar: todo va por log. |
| Otro agente (repo `ps3-g923-driver.`) | PKG de diagnóstico | Instala, el volante parpadea y se apaga, la app no abre. Su app solo imprime texto, no usa USB. |
| **v0.2 / etapa 3** | Registrar drivers USB, despertar | **El volante prende y calibra.** Falló el registro de `C26E` por nombre de driver repetido, y `tx` con basura (puntero de 32 bits). |
| **v0.3 / etapa 3** | Un solo driver con rango de PID, `usb_alloc` | **Lectura completa**: giro, pedales, cruceta y botones en tiempo real (~158/s). |
| **v0.4 / etapa 4** | Control virtual con el mapa de botones | **Registro OK (puerto 1)**, LX siguió el giro (0-252), L2 y triángulo llegaron. Se cierra sola a los 2 min. Ver `scripts/analizar_log.py` sobre ese log. |
| Plugin v1 (fake) | `loadprx.ps3` | Sin rastros. |
| Plugin v2 (fake) | Tres rastros independientes | Sin rastros: el plugin no se ejecutó. |
| Comparación de firma | `inspeccionar_self.py` contra PS3xPAD | Única diferencia: revisión de clave `0x8000` (fake) vs `0x001C`. |

## Qué sabemos y qué no

Confirmado:
- Comando de despertar, formato del reporte, mapa de botones, pedales (ver `docs/PROTOCOLO_G923.md`).
- El control virtual se registra y recibe datos mientras la app corre.
- Se puede compilar un `.sprx` con herramientas libres (PS3DK) y el verificador del compilador lo da por válido.

Sin confirmar:
- Que la firma fake sea la causa de que el plugin no se ejecute.
- Que PS3DK genere módulos que la PS3 real acepte (su documentación lo marca como probado solo en emulador).
- Sentido físico del giro; rueda 15; diagonales de la cruceta; presiones de pedales en el control virtual (la lectura de vuelta no las muestra).
- Si el control virtual llega a un juego aun con el plugin cargado (faltan los syscalls 573/574 como en PS3xPAD).

## Bloqueo actual

Re-firmar `g923_plugin_test.prx` con firma normal (revisiones `1C` y `0A`) y probarlo con `loadprx`.
Requiere una herramienta de firma con claves que este proyecto no incluye. Detalles y comando en `docs/PLUGIN_FIRMA.md`.

## Qué pasa según el resultado de ese paso

- **El plugin deja rastros:** el camino sigue abierto. Siguiente: pasar la lectura USB y el control virtual al plugin, agregar los syscalls 573/574 y probar con Gran Turismo 6.
- **Sigue sin dejar rastros con firma normal:** probar `boot_plugins.txt` (otro mecanismo de carga, riesgo mayor: si el plugin cuelga el arranque, apagar y encender sin activar HEN basta para volver a la normalidad). Si tampoco: el proyecto se cierra en el control virtual de la app, según la regla del proyecto.

## Qué esperar aunque todo salga bien

- Los juegos verían un **control común**: giro por el stick izquierdo (256 pasos), pedales como L2/R2.
- Sin fuerza (force feedback). Captura de esos comandos: pendiente, con baja probabilidad.
- Que el juego lo trate como volante (con 900° y fuerza) sería un trabajo aparte y mucho más incierto.

Estimación de probabilidad de llegar a "juegos lo usan": ~10-15 % (depende del re-firmado).

## Pendientes menores
- Asignar `+`, `−` y la rueda 15; verificar el sentido del giro y la zona muerta.
- Ver si el volante sigue despierto (`C26E`) después de cerrar la app.
- App de LG (webOS), otro proyecto: estacionado.
