# Puesta en marcha: bitácora de problemas

[← Volver al README](../README.md)

Lo que salió mal en el laboratorio, cómo lo diagnosticamos y qué cambiamos. Fechas de 2026.

## 30 de noviembre: entender lo que había

El PLC ya tenía el programa base de la planta (lazos de nivel con las válvulas proporcionales, pantallas generales). Subimos el programa del PLC con «Upload device as new station», comparamos online/offline para confirmar que era idéntico al proyecto entregado y vimos que el lazo de caudal no existía: las variables de habilitación y consigna estaban creadas, pero ningún bloque las usaba.

## 1 de diciembre: caracterización y primera versión del lazo

- **Curva de la bomba** de 10 a 60 Hz ([docs/02](02-caracterizacion.md)): definió los límites de salida del PID (25 a 83 %) y el rango de consigna.
- **Primera habilitación:** el PID quedó en `State 0` con `ErrorBits 16#00000801` (0800: tiempo de muestreo; 0001: valor real fuera de límites) y la frecuencia congelada en el último valor manual. **Causa:** el bloque se llama solo con el lazo habilitado, así que al rehabilitarlo detecta un tiempo de muestreo anómalo, y con la reacción a error «inactivo» se apaga. **Arreglo:** reacción a error «valor de salida actual», límites del valor real de 0 a 47 L/min, `ErrorAck` y la conversión a hercios en una red propia.
- **TIA Portal se cerraba al compilar** en un portátil (seis veces). El informe de error mostraba una `NullReferenceException` en el cálculo SHA-256 de .NET dentro del paso de OPC UA del compilado completo. Cada bloque compilaba bien por separado y el proyecto original fallaba igual, así que el problema era del equipo, no del programa. Compilamos y cargamos desde el PC del laboratorio.

## 1 al 3 de diciembre: el circuito no daba para un lazo continuo

- **Prueba de desagüe** a 30 Hz con V5 y V10: T2 subía sin parar. El desagüe por V10 no alcanza a evacuar el caudal de la bomba, así que un circuito «T1 → T2 → T1» no sirve para regular de forma continua.
- **Rediseño:** la bomba nunca se apaga y los dos tanques alternan por histéresis; V3 da salida cuando los dos están llenos.

## 3 de diciembre: las válvulas eran normalmente abiertas

**Síntomas:** T2 y T3 se llenaban a la vez sin que el programa abriera sus entradas; T2 se vaciaba con la bomba parada; V3 seguía pasando agua con su salida en 0 y se cerraba al activar la perturbación.

**Diagnóstico:** V2, V3, V5, V7, V10 y V12 son normalmente abiertas: la salida en 1 las cierra. Lo confirmamos con el proyecto base de otro semestre y con pruebas en manual, observando el estado físico de cada válvula.

**Arreglo:** reescribimos las ramas del lazo en el bloque de actuadores con la polaridad correcta (V5 se cierra con `T2_alto`, V7 con `T3_alto`, V3 se cierra salvo alivio o perturbación) y medimos llenados y vaciados reales ([docs/02](02-caracterizacion.md)).

**Resultado:** el lazo reguló: consigna 18 L/min estable con el variador cerca de 26 Hz; consigna 25 L/min con 25,4 L/min a 36,4 Hz.

## 4 de diciembre: T3 «se quedaba a la mitad»

Había dos explicaciones posibles: un límite demasiado bajo (escala) o un equilibrio entre lo que entra y lo que sale por V12. Medimos el máximo de LT03 con el tanque lleno (95 cm): era el límite. Lo subimos a 90 cm con 75 cm de límite bajo, la misma banda de 15 cm que T2.

## 5 de diciembre: HMI y revisión sin abrir TIA

Las pantallas se armaron en un portátil y se revisaron leyendo el índice de búsqueda del proyecto con [tools/tia_hmi_indice.py](../tools/tia_hmi_indice.py), que lista cada objeto con su variable, eventos y animaciones. La revisión encontró diez errores antes de cargar el panel, entre ellos:

- botones de navegación que abrían la pantalla equivocada;
- un botón «Regresar» copiado de otra pantalla que apagaba un lazo de nivel ajeno;
- campos de frecuencia y de válvulas proporcionales que el operador podía escribir;
- la consigna sin rango;
- la elipse de V2 leyendo la orden del panel en lugar de la salida real.

También detectamos que la copia del portátil tenía los límites viejos de T3 mientras que el PLC ya tenía los nuevos, y la igualamos antes de seguir.

## 7 de diciembre: protección de la bomba

Añadimos un permisivo a la red de la bomba: `On_Bomba_M1` solo se activa con T1 a 20 cm o más, para que la bomba no aspire en seco cuando T2 y T3 se llevan casi toda el agua. Va en serie después de todas las órdenes de marcha, así que corta también el modo manual ([docs/04](04-logica-de-niveles.md#protección-de-la-bomba-nivel-de-t1)).

El primer intento comparaba la entrada sin escalar `sensor_presion_pt01`, que está en cuentas del convertidor (0 a 27648) y no en cm. La comparación quedó con la medida escalada `"Sens_Analog_DB".PT01_OUT`. La variable `pt01_out` que se ve en el panel es del HMI: desde el PLC hay que leer la del bloque de datos.

## Lo que aprendimos

1. **Caracterizar antes de controlar.** La curva de la bomba fijó los límites del PID y el rango de consigna.
2. **Verificar cada actuador.** La polaridad de las válvulas explicaba casi todos los comportamientos «raros».
3. **La seguridad va en el PLC.** Límites fijos, estado seguro al deshabilitar, una salida de alivio para la bomba y un permisivo que no la deja marchar en seco.
4. **Una sola copia del proyecto.** Comparar online/offline antes de cada carga evitó pisar cambios entre equipos.
