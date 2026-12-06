# HMI en WinCC (TP1500 Comfort)

[← Volver al README](../README.md)

![Pantalla Flujo en la simulación de WinCC](img/hmi-flujo-simulacion-tia.png)
<sub>Pantalla Flujo en la simulación de TIA Portal V16. El indicador de arriba a la derecha marca los dos avisos forzados (T2 en 86 cm y T3 en 94 cm); abajo, la ventana de avisos abierta.</sub>

## Pantallas

### Flujo

- **P&ID de la planta** con cada válvula representada por una elipse: verde abierta, rojo cerrada.
- **Recuadro «LAZO FT01»:** caudal en grande, consigna (entrada de 8 a 27 L/min), frecuencia del variador, estado del PID y los botones **Activar control de Flujo** y **Perturbación V3**.
- **Fase de cada tanque** (Llenando / Vaciando), las líneas de los límites sobre cada barra de nivel y los avisos de modo manual y de error del PID.
- Navegación a Flujo ajustes y Flujo metricas, regreso al menú y paro de emergencia.

### Flujo ajustes

- Estado del PID, ganancia proporcional y tiempo de integración (solo lectura).
- **Prueba de escalones:** botones de 12, 18 y 24 L/min (`SetTag` sobre la consigna), consigna y caudal actuales.
- **Histéresis de niveles:** barras, límites y fase de T2 y T3, solo lectura.

### Flujo metricas

- Curva de **caudal** (eje izquierdo, 0 a 30 L/min), **consigna** y **frecuencia** (eje derecho, 0 a 60 Hz), 5 minutos a la vista.
- Curva de **niveles** de T2 y T3 (0 a 120 cm), 10 minutos a la vista.

## Decisiones de diseño

| Decisión | Por qué |
|---|---|
| Cada elipse lee la **salida física** (%Q) de su válvula, no la orden del operador, y los colores se invierten en las normalmente abiertas | El operador ve el estado real de la planta |
| Campos de las válvulas proporcionales y de la frecuencia en **solo lectura** | En automático esas válvulas conservan lo que se escriba, y la frecuencia la escribe el PID cada 100 ms |
| Rango de la consigna (8 a 27) en la **variable HMI** | Así el panel rechaza el valor y el teclado muestra mínimo y máximo |
| El estado del PID solo se ve con el lazo habilitado; si no, «Lazo apagado» | Con `EN` en 0 el `PID_Compact` no se ejecuta y `State` se queda en su último valor (3, automático) |
| La frecuencia solo se ve con la bomba en marcha | Al parar, la variable conserva los últimos hercios |
| Navegar entre las tres pantallas no apaga el lazo; «Regresar al menú» sí (y la perturbación) | Salir del lazo deja la planta en estado seguro |
| Límites de histéresis fijos | Seguridad: nadie puede subirlos por encima del borde desde el panel |
| Avisos analógicos con **banda muerta** de 2 cm al desaparecer | El ultrasonido tiene ruido y el aviso no debe parpadear |
| Ciclo de adquisición de 500 ms en las variables que cambian | Respuesta visible sin cargar la comunicación |

## Variables HMI del lazo

Tabla completa en [hmi/variables-hmi.csv](../hmi/variables-hmi.csv).

| Variable HMI | Variable del PLC | Tipo |
|---|---|---|
| `pid_data_habilitar_ft01+m1` | `"PID_Data"."Habilitar_FT01+M1"` | Bool |
| `pid_data_setpoint_ft01` | `"PID_Data".Setpoint_FT01` (rango 8 a 27) | Real |
| `pid_ft01_state` · `pid_ft01_error` | `"PID_FT01".State` · `.Error` | Int · Bool |
| `pid_ft01_gain` · `pid_ft01_ti` | `"PID_FT01".Retain.CtrlParams.Gain` · `.Ti` | Real |
| `t2_alto` · `t3_alto` · `perturbacion_ft01` | %M10.1 · %M10.2 · %M10.0 | Bool |
| `q_bomba_m1` | `"On_Bomba_M1"` %Q0.0 | Bool |
| `val_v2`, `val_v3_in_t1`, `valv_v5_in_t2`, `val_v7_in_t3`… | Salidas %Q de cada válvula | Bool |

## Listas de textos

| Lista | Tipo | Valores |
|---|---|---|
| `TL_EstadoPID` | Valor/rango | 0 Inactivo · 1 Pretuning · 2 Ajuste fino · 3 Automático · 4 Manual · 5 Sustituto |
| `TL_Fase` | Bit | 0 Llenando · 1 Vaciando |

## Avisos

| Aviso | Disparo | Clase | Banda muerta |
|---|---|---|---|
| T2 cerca del borde | `pt02_out` > 85 | Warnings | 2, al desaparecer |
| T3 cerca del borde | `lt03` > 93 | Warnings | 2, al desaparecer |

En la imagen global hay un **indicador de avisos** (visible en todas las pantallas cuando hay avisos) que abre y cierra la **ventana de avisos** con `ShowAlarmWindow` en modo alternar.
