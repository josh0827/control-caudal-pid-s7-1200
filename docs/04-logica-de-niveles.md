# Lógica de niveles y válvulas

[← Volver al README](../README.md)

El lazo regula el caudal de forma continua. Los tanques no se controlan con el PID: se llenan y se vacían por histéresis, moviendo solo válvulas todo/nada. **La bomba nunca se apaga por nivel.**

## Histéresis por tanque

| Tanque | Bit | Se pone en 1 (llena hasta) | Se pone en 0 (vacía hasta) |
|---|---|---|---|
| T2 | `T2_alto` (%M10.1) | PT02 ≥ 75 cm | PT02 ≤ 60 cm |
| T3 | `T3_alto` (%M10.2) | LT03 ≥ 90 cm | LT03 ≤ 75 cm |

El límite de T3 sale de una medida: LT03 llega como máximo a 95 cm, así que el llenado se corta en 90 y deja 5 cm de margen. Al principio estaba en 75 y el tanque parecía "quedarse a la mitad".

## Qué hace cada válvula

V3, V5 y V7 son normalmente abiertas: la salida en 1 las **cierra**.

| Válvula | Se cierra cuando… | Efecto |
|---|---|---|
| V5 (entrada a T2) | lazo habilitado y `T2_alto` | T2 deja de llenar y se vacía por V10 |
| V7 (entrada a T3) | lazo habilitado y `T3_alto` | T3 deja de llenar y se vacía por V12 |
| V3 (retorno a T1) | lazo habilitado, **sin** `V3_FT01` y **sin** perturbación | Todo el caudal va a los tanques |
| V10 y V12 (desagües) | nunca, en este lazo | Desagüe continuo a T1 |

## Alivio por V3

Si los dos tanques están arriba, V5 y V7 quedan cerradas. Para que la bomba no empuje contra todo cerrado, un temporizador **TOF de 10 s** activa `V3_FT01` (%M10.3) mientras `Habilitar AND T2_alto AND T3_alto`, y V3 se abre: el agua vuelve a T1. Cuando uno de los tanques baja a su límite y vuelve a llenar, V3 sigue abierta 10 s más y luego se cierra.

## Arranque siempre llenando

Un flanco positivo de `Habilitar_FT01+M1` (marca de flanco `Flanco_Hab_FT01`, %M10.4) pone en 0 `T2_alto` y `T3_alto`. Las redes de histéresis van después: si un tanque ya está por encima de su límite, vuelve a marcarse alto en el mismo ciclo.

## Seguridad

| Situación | Qué pasa |
|---|---|
| Lazo deshabilitado o «Regresar al menú» | La bomba para; V3, V5, V7, V10 y V12 quedan abiertas y los tanques se vacían a T1. Salir de la pantalla del lazo lo apaga junto con la perturbación |
| Paro de emergencia | La bomba se detiene (`On_Bomba_M1` incluye `NOT Emergencia`) |
| Modo manual con el lazo habilitado | El PID deja de ejecutarse y el panel lo avisa en amarillo |
| Consigna fuera de rango | El panel rechaza valores fuera de 8 a 27 L/min |
| Nivel cerca del borde | Avisos: T2 > 85 cm y T3 > 93 cm, con banda muerta de 2 cm |
| Límites de histéresis | Fijos en el PLC: no se pueden cambiar desde el panel |
