# Caracterización de la planta

[← Volver al README](../README.md)

Antes de programar el PID medimos cómo responde la planta. Dos pruebas, ambas en modo manual desde el panel.

## 1. Curva de la bomba (1 de diciembre de 2026)

**Método:** consigna del variador fija desde el panel, esperar a que el caudal se estabilice y leer FT01. Datos: [data/caracterizacion_bomba_2026-12-01.csv](../data/caracterizacion_bomba_2026-12-01.csv).

| Frecuencia (Hz) | 10 | 15 | 20 | 25 | 30 | 40 | 50 | 60 |
|---|---|---|---|---|---|---|---|---|
| Caudal FT01 (L/min) | 0,96 | 6,29 | 11,07 | 14,66 | 18,56 | 25,08 | 30,59 | 33,82 |

![Curva de la bomba](img/caracterizacion-bomba.png)

**Lo que muestra:**

- El agua empieza a subir hacia los **9 Hz**: por debajo, la bomba no vence la altura.
- La ganancia de la planta no es constante: cerca de **1,0 L/min por Hz** entre 10 y 20 Hz, **0,55** entre 40 y 50 Hz y **0,32** entre 50 y 60 Hz. La planta no es lineal.
- El variador sigue la consigna del panel con una diferencia de ±0,15 Hz.
- Las rampas del variador son de 10 s (parámetros P1120 y P1121): limitan qué tan rápido puede cambiar el caudal.

**Decisiones que salieron de aquí:**

| Decisión | Razón |
|---|---|
| Salida del PID entre 25 y 83 % (15 a 50 Hz) | Por debajo de 15 Hz casi no hay caudal y por encima de 50 Hz la bomba casi no da más: fuera de ese rango el PID solo acumularía error |
| Consigna aceptada de 8 a 27 L/min | Queda dentro de lo que la bomba entrega entre 15 y 50 Hz, con margen |
| Controlador PI | La integral corrige el error estacionario que deja la no linealidad; la derivada amplificaría el ruido de FT01 |

## 2. Llenado y vaciado de los tanques (3 de diciembre de 2026)

Bomba a 26 Hz. Datos: [data/pruebas_valvulas_2026-12-03.csv](../data/pruebas_valvulas_2026-12-03.csv).

| Prueba | Resultado |
|---|---|
| Solo V3 abierta | FT01 = 17,5 L/min |
| Vaciado de T2 por V10 | −16 cm/min |
| Vaciado de T3 por V12 | −17 cm/min |
| Llenado de T2 por V5 | +3,2 cm/min con V3 abierta; +21 cm/min con V3 cerrada |
| Llenado de T3 por V7 | +2,4 cm/min con V3 abierta; +24 cm/min con V3 cerrada |

**Lo que muestra:** con V3 abierta, el retorno a T1 se lleva entre el 85 y el 90 % del caudal. Por eso V3 se cierra mientras los tanques llenan, se usa como alivio cuando los dos están llenos, y abrirla a propósito es una buena perturbación para demostrar el lazo.
