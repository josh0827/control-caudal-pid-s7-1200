# Programa del PLC (S7-1200, TIA Portal V16)

[← Volver al README](../README.md)

El programa está en **KOP** (diagrama de contactos). Aquí está documentada la parte del lazo de caudal FT01: el resto del programa (lazos de nivel con válvulas proporcionales, calibración, modo manual) viene del proyecto base de la planta.

| Archivo | Contenido |
|---|---|
| [redes-kop.md](redes-kop.md) | Cada red del lazo dibujada en texto y explicada |
| [scl/lazo_ft01_equivalente.scl](scl/lazo_ft01_equivalente.scl) | La misma lógica transcrita a SCL, para leerla de corrido |
| [variables.csv](variables.csv) | Variables del PLC que usa el lazo, con su dirección |

## Estructura del programa

| Bloque | Tipo | Papel en el lazo |
|---|---|---|
| `OB1` | Ciclo principal | Programa base de la planta |
| `OB30` | Interrupción cíclica, 100 ms | `PID_Compact` del caudal, conversión a Hz, histéresis de niveles y alivio por V3 |
| `Sens_Analog` (FB1) | FB | Escala FT01, PT01, PT02 y LT03 con `NORM_X` y `SCALE_X` |
| `Actuadores` (FB2) | FB | Marcha y velocidad de la bomba (con el permisivo por nivel de T1); salidas de las válvulas |
| `Filtro_LT03` (FB3) | FB en SCL | Filtra la medida del ultrasonido |
| `PID_Data` | DB global | Habilitaciones y consignas de los lazos |
| `PID_FT01` | DB de instancia | Instancia del `PID_Compact` de caudal |

## Lo que añadimos para el lazo de caudal

- **OB30:** la red del `PID_Compact`, la conversión × 0,6 a hercios, el flanco de arranque, las cuatro redes de histéresis y el TOF del alivio por V3. Además, la habilitación del lazo entra en el OR que pone en marcha la bomba.
- **Actuadores:** las ramas del lazo en V3, V5 y V7, escritas para válvulas normalmente abiertas, y el permisivo de la bomba `"Sens_Analog_DB".PT01_OUT >= 20.0` (nivel de T1).
- **Marcas:** `perturbacion_FT01` %M10.0, `T2_alto` %M10.1, `T3_alto` %M10.2, `V3_FT01` %M10.3, `Flanco_Hab_FT01` %M10.4.

Antes de cada carga hacíamos **Comparar online/offline**: el PLC del laboratorio lo comparten varios grupos.
