# Control PID de caudal en una planta de tanques

**PLC S7-1200 · TIA Portal V16 · KOP · PID_Compact · variador SINAMICS V20 · HMI TP1500 Comfort (WinCC)**

[Demo interactiva](https://josh0827.github.io/control-caudal-pid-s7-1200/) · [Documentación](docs/) · [Lógica del PLC](plc/) · [Datos medidos](data/)

![Pantalla Flujo del panel TP1500 en la simulación de WinCC](docs/img/hmi-flujo-simulacion-tia.png)
<sub>Pantalla Flujo del panel, en la simulación de WinCC (TIA Portal V16). Verde es válvula abierta y rojo cerrada; arriba a la derecha, el indicador con dos avisos de nivel alto forzados para la prueba.</sub>

Proyecto final de Automatización Industrial (Ingeniería Electrónica, Universidad Nacional de Colombia, sede Manizales, 2026). En una planta de tanques real del laboratorio diseñamos, programamos y pusimos en marcha un **lazo cerrado que mantiene el caudal en la consigna moviendo la velocidad de la bomba**, una lógica de válvulas que llena y vacía dos tanques sin rebosar, y el HMI para operarlo.

## Lo más destacado

- **Lazo PI con `PID_Compact`** en una interrupción cíclica de 100 ms. La salida está acotada a la zona útil de la bomba, que medimos antes con una caracterización de 10 a 60 Hz.
- **Dos tanques gestionados con histéresis independientes**, alivio por la válvula de retorno con retardo TOF y arranque siempre llenando: la bomba nunca trabaja contra válvulas cerradas ni se apaga por el nivel de T2 o T3.
- **Protección de la bomba contra la marcha en seco:** solo arranca con T1 a 20 cm o más (PT01). El permisivo está en la red de la bomba, después de todas las órdenes de marcha, así que actúa también en modo manual.
- **Diagnóstico en planta:** por el comportamiento de los tanques descubrimos que cinco válvulas eran normalmente abiertas, y reescribimos la lógica con la polaridad correcta.
- **HMI de tres pantallas en WinCC:** muestra el estado físico real de cada válvula, avisos analógicos con banda muerta, escalones de prueba y curvas en vivo.
- **Herramienta propia en Python** para revisar las pantallas y variables de un proyecto TIA sin abrir TIA, leyendo su índice de búsqueda ([tools/](tools/)).

## Resultados

| Prueba (laboratorio, 3 de diciembre de 2026) | Resultado |
|---|---|
| Consigna 18 L/min | Estable, con el variador cerca de 26 Hz |
| Consigna 25 L/min | 25,4 L/min con el variador a 36,4 Hz |
| Caracterización de la bomba (1 de diciembre) | 8 puntos entre 10 y 60 Hz; el caudal empieza hacia los 9 Hz y la curva se aplana arriba ([datos](data/caracterizacion_bomba_2026-12-01.csv)) |

La prueba de escalones 18 → 12 → 24 → 18 L/min, con sobreimpulso y tiempo de establecimiento, se agrega al terminarla.

![Caracterización de la bomba](docs/img/caracterizacion-bomba.png)

## Cómo funciona

### Arquitectura

![Arquitectura del sistema](docs/img/arquitectura.svg)

El PLC lee el caudal (FT01) y los niveles (PT01 en T1, PT02 en T2, LT03 en T3), ejecuta el PID y la lógica de niveles, manda la frecuencia al variador por una salida analógica y abre o cierra las válvulas. El operador trabaja desde el panel TP1500, conectado por PROFINET. Detalle de equipos y direcciones en [docs/01-planta-e-instrumentacion.md](docs/01-planta-e-instrumentacion.md).

### El lazo cerrado

![Diagrama de bloques del lazo](docs/img/lazo-cerrado.svg)

Cada 100 ms el `PID_Compact` compara la consigna con FT01 y calcula una salida que se limita a 25-83 %. Multiplicada por 0,6 da de 15 a 50 Hz para el variador. Abrir V3 cambia la resistencia del circuito y sirve como perturbación para la demostración. Configuración y razones en [docs/03-lazo-de-control.md](docs/03-lazo-de-control.md).

### La planta y la lógica de niveles

<img src="docs/img/planta.png" alt="Esquema de la planta con el agua circulando" width="640">

La bomba M1 sube el agua de T1, pasa por FT01 y la reparte a T2 (V5) y T3 (V7); V3 la devuelve a T1 y los tanques se desaguan por V10 y V12.

| Tanque | Llena hasta | Vacía hasta | Sensor |
|---|---|---|---|
| T2 | 75 cm | 60 cm | PT02 (presión) |
| T3 | 90 cm | 75 cm | LT03 (ultrasonido; llega como máximo a 95 cm) |

Cuando un tanque llega arriba se cierra su entrada. Si los dos están arriba, V3 se abre para que el agua vuelva a T1, y se cierra 10 s después de que uno vuelva a llenar. Los límites están fijos en el PLC por seguridad. Además, la bomba solo marcha con T1 a 20 cm o más, para no aspirar en seco. Detalle en [docs/04-logica-de-niveles.md](docs/04-logica-de-niveles.md).

## HMI

| Pantalla | Para qué |
|---|---|
| Flujo | Planta en vivo, estado real de cada válvula, recuadro del lazo (caudal, consigna, frecuencia, estado del PID), botones de habilitar y perturbación |
| Flujo ajustes | Ganancia y tiempo de integración, escalones de consigna 12 / 18 / 24 L/min, histéresis de niveles (solo lectura) |
| Flujo metricas | Curvas de caudal, consigna y frecuencia; curvas de nivel de T2 y T3 |
| Avisos | T2 por encima de 85 cm y T3 por encima de 93 cm, con banda muerta de 2 cm |

![Curvas de la pantalla Métricas en la demo](docs/img/demo-metricas.png)
<sub>Curvas de la [demo interactiva](https://josh0827.github.io/control-caudal-pid-s7-1200/), que reproduce las pantallas sobre una simulación de la planta construida con la curva medida de la bomba: escalones 18 → 24 → 12 → 18 L/min. No son datos de la planta real.</sub>

Decisiones de diseño, variables y avisos en [docs/05-hmi.md](docs/05-hmi.md).

## Problemas reales y cómo los resolvimos

- **Tanques que se llenaban solos y una válvula que "nunca cerraba":** eran válvulas normalmente abiertas. Reescribimos la lógica para que la salida en 1 signifique cerrar.
- **PID en error al habilitarlo** (`ErrorBits 16#00000801`: tiempo de muestreo y valor real fuera de límites): configuramos la reacción a error, los límites del valor real y el reconocimiento.
- **Un tanque que no se vaciaba lo bastante rápido** con la bomba a caudal constante: rediseñamos el circuito para que la bomba nunca se detenga y los tanques alternen por histéresis.
- **T3 "se quedaba a la mitad":** el límite estaba por debajo de lo que el sensor permitía; lo fijamos en 90 cm a partir del máximo medido de 95.
- **TIA Portal se cerraba al compilar en un portátil:** el informe de error apuntaba al paso de OPC UA (hash SHA-256 de .NET); compilamos y cargamos desde el PC del laboratorio.

Bitácora completa en [docs/06-puesta-en-marcha.md](docs/06-puesta-en-marcha.md).

## Estructura del repositorio

```
├── docs/                 documentación por tema, imágenes y la demo (index.html, publicada en GitHub Pages)
├── plc/                  lógica del lazo: redes KOP explicadas, transcripción en SCL y tabla de variables
├── hmi/                  variables HMI y avisos del lazo
├── data/                 mediciones de la planta (CSV)
└── tools/                lector del índice de búsqueda de un proyecto TIA (Python)
```

No incluimos los archivos del proyecto de TIA Portal: parten del proyecto base de la planta que entregó el curso, con pantallas y lazos de otros grupos. Lo documentado aquí es nuestro aporte: el lazo de caudal FT01, su lógica de válvulas, las pantallas Flujo y los avisos.

## Equipo

Juan Esteban ([@Juaano28](https://github.com/Juaano28)), Nicolás ([@NicoCasPer](https://github.com/NicoCasPer)) y Joshua ([@josh0827](https://github.com/josh0827)), estudiantes de Ingeniería Electrónica de la Universidad Nacional de Colombia, sede Manizales.

## In English

Final project for an Industrial Automation course (Electronic Engineering, Universidad Nacional de Colombia). On a real tank plant we designed, programmed and commissioned a **closed-loop flow controller**: a Siemens S7-1200 runs a `PID_Compact` (PI, 100 ms cyclic interrupt) that keeps the flow measured by FT01 at its setpoint by driving a SINAMICS V20 frequency converter and pump. A valve logic with independent hysteresis per tank fills and drains two tanks without overflow, with a relief path that keeps the pump from ever pushing against closed valves, and a sump-level interlock (PT01 ≥ 20 cm) that keeps the pump from running dry in every mode. A three-screen WinCC HMI on a TP1500 Comfort panel shows the real physical state of every valve, analog alarms with deadband, setpoint steps and live trends. Highlights include a pump characterization that set the controller's output limits, on-site diagnosis of normally-open valves, and a Python tool that reads a TIA Portal project's search index to review HMI screens without opening TIA. Results: stable at 18 L/min (about 26 Hz) and 25.4 L/min at 36.4 Hz for a 25 L/min setpoint.

## Licencia

Código y documentación bajo licencia [MIT](LICENSE).
