# Protocolo del G923 (versión Xbox/PC) y mapa a control de PS3

Todo lo de este documento fue **observado en la PS3 real** (logs de la app), salvo
lo marcado como "sin confirmar".

## 1. Identidad USB

| Modo | VID:PID | Clase | Endpoints |
|---|---|---|---|
| Al enchufar | `046D:C26D` | FF/47/D0 (Xbox) | `0x01` OUT, `0x81` IN |
| Después de despertar | `046D:C26E` | HID (clase 03), interfaz 0 | `0x81` IN, `0x01` OUT |

## 2. Despertar

Después de `SET_CONFIGURATION`, mandar **un solo paquete de 5 bytes** al endpoint `0x01`:

```
0F 00 01 01 42
```

El volante se calibra (gira solo) y se reinicia en ~1,3 s reapareciendo como `C26E`.
Es el mismo comando que usa G HUB.

## 3. Reporte de entrada (modo `C26E`)

11 bytes, ID de reporte `0x01`, unos 158 por segundo mientras algo cambia (si no
tocás nada, casi no llegan).

| Byte | Contenido |
|---|---|
| 0 | `0x01` (ID de reporte) |
| 1 (bits bajos) | cruceta: `r[1] & 0x0F` |
| 1 (bits altos), 2, 3, 4 (3 bits) | 23 botones: `(r1>>4) \| r2<<4 \| r3<<12 \| (r4&7)<<20` |
| 5-6 | giro, 16 bits little-endian |
| 7 | Y = **acelerador** |
| 8 | Z = **freno** |
| 9 | Rz = **embrague** |
| 10 | `& 7` = 5 constante (sin uso) |

### Giro
Rango completo ≈ 0..65535, centro ≈ 32608. Al girar hacia un lado baja a ~0 y
hacia el otro sube a ~65500. **Sin confirmar** qué lado físico es cuál.

### Pedales
| Pedal | Reposo | Pisado |
|---|---|---|
| Acelerador (Y) | ≈ 220-240 (con ruido ±5) | 0 |
| Freno (Z) | 255 | ≈ 3-11 |
| Embrague (Rz) | 255 | 0 |

### Cruceta (invertida respecto de HID estándar)
`8` = suelta · `0` arriba · `4` abajo · `6` derecha · `2` izquierda ·
diagonales (sin confirmar): `7` arriba+derecha, `1` arriba+izquierda, `3` abajo+izquierda, `5` abajo+derecha.

### Botones (máscara de los 23 bits)

| Máscara | Botón físico |
|---|---|
| `0x000010` | leva derecha |
| `0x000020` | leva izquierda |
| `0x000001` | X |
| `0x000002` | B |
| `0x000004` | A |
| `0x000008` | Y |
| `0x000080` | vista (9) |
| `0x000040` | menú (10) |
| `0x000200` | LSB (11) |
| `0x000100` | RSB (12) |
| `0x040000` | + (13) |
| `0x080000` | − (14) |
| `0x400000`, `0x200000`, `0x100000` | rueda derecha (15): no se resolvió cuál es giro y cuál pulsación |

## 4. Traducción al control virtual de PS3 (etapa 4)

Formato `padData` de 24 bytes usado por `ioPadLddDataInsert`:

| Posición | Contenido |
|---|---|
| `[2]` botones 1 | LEFT `0x80`, DOWN `0x40`, RIGHT `0x20`, UP `0x10`, START `0x08`, R3 `0x04`, L3 `0x02`, SELECT `0x01` |
| `[3]` botones 2 | SQUARE `0x80`, CROSS `0x40`, CIRCLE `0x20`, TRIANGLE `0x10`, R1 `0x08`, L1 `0x04`, R2 `0x02`, L2 `0x01` |
| `[4..7]` | stick: RX, RY, LX, LY (centro `0x80`) |
| `[8..19]` | presiones: RIGHT, LEFT, UP, DOWN, TRIANGLE, CIRCLE, CROSS, SQUARE, L1, R1, L2, R2 |
| `[20..23]` | sensores (centro `0x200`) |

Mapa que usa la app:

| Volante | Control PS3 |
|---|---|
| Giro (16 bits) | LX = giro >> 8 |
| Acelerador | R2 (presión y bit) |
| Freno | L2 (presión y bit) |
| Embrague | RY (0x80 - embrague/2) |
| Cruceta | cruceta |
| Leva derecha / izquierda | R1 / L1 |
| X / B / A / Y | Cuadrado / Círculo / Cruz / Triángulo |
| Menú / Vista | START / SELECT |
| LSB / RSB | L3 / R3 |
| `+`, `−`, rueda 15 | sin asignar |

Verificado en el log de la etapa 4: LX siguió el giro de 0 a 252, el freno dio L2
(`D2=0001`), Y dio triángulo (`D2=0010`). La cruceta y las presiones de pedales
no se pudieron ver en la lectura de vuelta (se leen 8 bytes).
