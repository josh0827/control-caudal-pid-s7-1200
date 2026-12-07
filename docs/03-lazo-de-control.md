# El lazo de control de caudal

[← Volver al README](../README.md)

![Diagrama de bloques](img/lazo-cerrado.svg)

## Qué hace cada bloque

| Bloque | Qué hace | Dónde está |
|---|---|---|
| Consigna r | El operador la escribe en el panel, de 8 a 27 L/min | `"PID_Data".Setpoint_FT01` |
| Comparador y PI | Calcula el error y la salida u (0 a 100 %) | `PID_Compact` con instancia `PID_FT01`, en el OB30 |
| × 0,6 | Convierte el porcentaje en hercios: 100 % = 60 Hz | Red propia en el OB30, escribe `"Actuadores_DB".Vel_variador_hmi` |
| Variador y bomba | El variador recibe 0 a 60 Hz por %QW80 y mueve M1 | FB `Actuadores` |
| Tuberías | Valvulería y tanques; V3 es la perturbación de la demostración | Planta |
| FT01 | Medida realimentada, 0 a 47 L/min | `"Sens_Analog_DB".FT01_OUT` |

## Configuración del `PID_Compact`

| Parámetro | Valor | Por qué |
|---|---|---|
| Tipo de regulación | Caudal volumétrico, L/min, sin invertir | Más frecuencia da más caudal |
| Entrada | `Input` (valor ya escalado), no `Input_PER` | El escalado se hace una vez en `Sens_Analog` |
| Límites del valor real | 0 a 47 L/min | Rango de FT01; fuera de él el PID marca error |
| Límites de la salida | 25 a 83 % (15 a 50 Hz) | Zona útil de la bomba medida en la [caracterización](02-caracterizacion.md) |
| Estructura | PI | La derivada amplificaría el ruido de FT01 |
| Reacción a error | Valor de salida actual mientras dura el error | Que un fallo transitorio no apague la bomba de golpe |
| Modo tras reinicio de la CPU | Automático | |
| Muestreo | OB30, interrupción cíclica de 100 ms | Tiempo de muestreo constante, muy por debajo de la dinámica del caudal (segundos) |

## Cuándo corre

El PID se ejecuta solo con `NOT "Actuadores_DB".Modo_manual AND "PID_Data"."Habilitar_FT01+M1"`. La conversión a hercios va en una red propia con las mismas condiciones, y no colgada de la salida ENO del PID: así la escritura de la frecuencia no depende de que el bloque termine sin error.

Con el lazo habilitado, `PID_Bomba` pone la bomba en marcha, siempre que T1 tenga 20 cm o más ([protección de la bomba](04-logica-de-niveles.md#protección-de-la-bomba-nivel-de-t1)). Al deshabilitarlo, la bomba para y `Vel_variador_hmi` conserva el último valor (el HMI oculta la frecuencia cuando la bomba está parada para no mostrar un valor viejo).

## Perturbaciones que el lazo corrige

- **Apertura de V3** (botón de perturbación del panel): el agua encuentra un camino más fácil, el caudal sube y el PID baja la frecuencia.
- **Cambios de fase de los tanques:** cada vez que V5, V7 o V3 cambian de estado cambia la resistencia del circuito. Es una perturbación de carga y el PID la absorbe sin que el operador intervenga.

## Sintonía

Los parámetros finales (ganancia y tiempo de integración) y la respuesta a escalones 18 → 12 → 24 → 18 L/min se documentan al cerrar la prueba en el laboratorio. La pantalla Flujo ajustes muestra los valores que tiene el PLC en ese momento.

La lógica completa, red por red, está en [plc/redes-kop.md](../plc/redes-kop.md).
