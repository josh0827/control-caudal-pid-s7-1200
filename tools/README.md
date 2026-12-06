# tia_hmi_indice.py: revisar un HMI de TIA Portal sin abrir TIA

[← Volver al README](../README.md)

Las pantallas de WinCC se guardan en binario dentro del proyecto de TIA Portal. Para revisar el HMI desde otro equipo (o mientras el proyecto está abierto en el laboratorio) escribimos este lector del **índice de búsqueda** del proyecto (`IM/SearchIndex`, un índice Lucene 2.9 que TIA mantiene al día con lo que hay en el editor).

Para cada pantalla lista sus objetos con:

- textos y nombres;
- la variable de cada campo de E/S (`TagValueForPropertyTagPage`);
- los eventos y funciones de sistema (`ActivateScreen`, `InvertBit`, `SetTag`…);
- las animaciones de apariencia y visibilidad con su variable y rango.

Con `--variables` lista además las variables HMI con su variable del PLC, tipo, ciclo de adquisición y rango.

## Uso

```
python -I tia_hmi_indice.py "<carpeta del proyecto TIA>" [pantalla ...] [--variables]
```

Ejemplo:

```
python -I tia_hmi_indice.py "D:/Proyectos/Planta_Tanques" flujo "flujo ajustes" --variables
```

Solo lee; no escribe nada en el proyecto. Solo usa la biblioteca estándar de Python 3.

## Limitaciones

- No da posiciones ni tamaños de los objetos: para eso hace falta una captura.
- Las curvas de los visores de tendencias no están en el índice.
- Probado con proyectos de TIA Portal V16 y paneles Comfort.

## Cómo funciona

1. Lee `segments_N` para saber qué segmentos tiene el índice y cuáles documentos están borrados (`.del`, incluido el formato con d-gaps).
2. De cada segmento lee los campos guardados (`.fdt`/`.fdx`), entre ellos `###id` y `###ImmediateParentId`, con los que arma el árbol pantalla → objeto → evento o animación.
3. Reconstruye el texto de cada propiedad desde los vectores de términos (`.tvf`), ordenando los términos por su posición.

Con él revisamos las pantallas del lazo y encontramos diez errores antes de cargar el panel ([bitácora](../docs/06-puesta-en-marcha.md)).
