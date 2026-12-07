# Planta e instrumentación

[← Volver al README](../README.md)

## Recorrido del agua

![Esquema de la planta](img/planta.png)

1. **T1** es el sumidero, abajo. La bomba **M1** toma el agua de T1 y la sube por la tubería vertical.
2. En la subida está el caudalímetro **FT01**, la medida del lazo. En paralelo hay un rotámetro con la válvula **V2**.
3. Arriba el agua se reparte: por **V5** entra a T2, por **V7** entra a T3 y por **V3** vuelve directo a T1.
4. T2 se desagua a T1 por **V10** y T3 por **V12**. **V8** acopla los dos tanques y **V13** y **V14** los vacían; en el lazo de caudal esas tres quedan cerradas.
5. **V4** y **V6** (entradas) y **V9** y **V11** (salidas) son proporcionales; en el lazo de caudal quedan en 0 %.

## Equipos y señales

| Tag | Equipo | Función en el lazo | Señal en el PLC |
|---|---|---|---|
| PLC | S7-1200, CPU 1214C DC/DC/DC (6ES7 214-1AG40-0XB0) | Controlador: PID y lógica de válvulas | |
| HMI | TP1500 Comfort (6AV2 124-0QC02-0AX1) | Operación y supervisión | PROFINET |
| M1 | Bomba | Actuador del lazo | Marcha: `On_Bomba_M1` %Q0.0 |
| V20 | Variador SINAMICS V20 | Fija la velocidad de M1 | Consigna: %QW80 (signal board SB 1232 AQ1), 0 a 60 Hz |
| FT01 | Caudalímetro | Medida del lazo | %IW64 (entrada analógica de la CPU), escalado 0 a 46,94 L/min |
| PT01 | Transmisor de presión de T1 | Nivel de T1 (cm): permisivo de marcha de la bomba | %IW112 (SM 1231 AI4) |
| PT02 | Transmisor de presión de T2 | Nivel de T2 (cm) | %IW114 (SM 1231 AI4) |
| LT03 | Sensor ultrasónico de T3 | Nivel de T3 (cm) | %IW146 (SM 1234 AI4/AQ2) |

### Válvulas todo/nada

| Válvula | Función | Tipo | Salida |
|---|---|---|---|
| V1 | Desagüe de T1 | Normalmente cerrada | %Q0.4 |
| V2 | Paso en paralelo al rotámetro | **Normalmente abierta** | %Q0.5 |
| V3 | Retorno directo a T1 | **Normalmente abierta** | %Q0.6 |
| V5 | Entrada a T2 | **Normalmente abierta** | %Q0.7 |
| V7 | Entrada a T3 | **Normalmente abierta** | %Q1.0 |
| V8 | Acople T2-T3 | Normalmente cerrada | %Q1.1 |
| V10 | Desagüe de T2 a T1 | **Normalmente abierta** | %Q8.0 |
| V12 | Desagüe de T3 a T1 | **Normalmente abierta** | %Q8.1 |
| V13 | Vaciado de T2 | Normalmente cerrada | %Q8.2 |
| V14 | Vaciado de T3 | Normalmente cerrada | %Q8.3 |

### Válvulas proporcionales

| Válvula | Función | Salida |
|---|---|---|
| V4 | Entrada a T2 | %QW128 (SM 1232 AQ2) |
| V6 | Entrada a T3 | %QW130 (SM 1232 AQ2) |
| V9 | Salida de T2 | %QW144 (SM 1234 AI4/AQ2) |
| V11 | Salida de T3 | %QW146 (SM 1234 AI4/AQ2) |

## Polaridad de las válvulas

Es el detalle que más afectó la puesta en marcha. En una válvula **normalmente abierta**, la salida del PLC en 0 la deja abierta y en 1 la cierra:

| Salida del PLC | Normalmente abierta (V2, V3, V5, V7, V10, V12) | Normalmente cerrada (V1, V8, V13, V14) |
|---|---|---|
| 0 | Abierta | Cerrada |
| 1 | Cerrada | Abierta |

Consecuencia práctica: al deshabilitar el lazo, o ante un paro, las cinco válvulas normalmente abiertas quedan abiertas y los tanques se vacían solos a T1. Es un estado seguro. El HMI pinta cada válvula según su estado físico, no según el bit de salida ([docs/05-hmi.md](05-hmi.md)).

## Escalado de las medidas

Las medidas se escalan en el bloque `Sens_Analog` con `NORM_X` y `SCALE_X`:

- **FT01:** de 887 a 27648 cuentas → de 0 a 46,94 L/min.
- **PT01:** de 0 a 27648 cuentas → de 0 a 330 cm, sin cero calibrado.
- **PT02 y LT03:** en cm, con el cero calibrado desde el panel (pantalla de calibración del proyecto base). LT03 pasa además por un filtro (`Filtro_LT03`, en SCL).
