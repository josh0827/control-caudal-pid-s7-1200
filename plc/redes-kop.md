# Redes KOP del lazo de caudal

[← Volver a plc](README.md)

Dibujo en texto de cada red, en el orden en que se ejecutan. `┤ ├` es un contacto normalmente abierto, `┤/├` uno normalmente cerrado y `┤P├` un flanco positivo.

## OB30 (interrupción cíclica, 100 ms)

### Marcha de la bomba por cualquier lazo

```
──┬── (habilitaciones de los lazos de nivel del proyecto base) ──┬──( )── "Actuadores_DB".PID_Bomba
  └──┤ ├── "PID_Data"."Habilitar_FT01+M1" ──────────────────────┘
```

Cualquier lazo habilitado pone en marcha la bomba. La rama de abajo es la que añadimos para el lazo de caudal.

### PID de caudal

```
──┤/├── "Actuadores_DB".Modo_manual ──┤ ├── "PID_Data"."Habilitar_FT01+M1" ──[EN  PID_Compact "PID_FT01"]
                                                     Setpoint := "PID_Data".Setpoint_FT01
                                                     Input    := "Sens_Analog_DB".FT01_OUT
                                                     Output   => #Salida_FT01            (Temp, Real, %)
```

### Conversión a hercios

```
──┤/├── "Actuadores_DB".Modo_manual ──┤ ├── "PID_Data"."Habilitar_FT01+M1" ──[MUL Real]
                                                     IN1 := #Salida_FT01
                                                     IN2 := 0.6
                                                     OUT => "Actuadores_DB".Vel_variador_hmi   (Hz)
```

Red propia con las mismas condiciones, no colgada del ENO del PID.

### Arranque siempre llenando

```
──┤P├── "PID_Data"."Habilitar_FT01+M1" ──┬──(R)── "T2_alto"
       "Flanco_Hab_FT01"                 └──(R)── "T3_alto"
```

### Histéresis de T2

```
──[CMP >= Real  "Sens_Analog_DB".PT02_OUT, 75.0]──(S)── "T2_alto"
──[CMP <= Real  "Sens_Analog_DB".PT02_OUT, 60.0]──(R)── "T2_alto"
```

### Histéresis de T3

```
──[CMP >= Real  "Sens_Analog_DB".LT03_OUT, 90.0]──(S)── "T3_alto"
──[CMP <= Real  "Sens_Analog_DB".LT03_OUT, 75.0]──(R)── "T3_alto"
```

### Alivio por V3

```
──┤ ├── "PID_Data"."Habilitar_FT01+M1" ──┤ ├── "T2_alto" ──┤ ├── "T3_alto" ──[TOF "IEC_Timer_0_DB", PT := T#10S]──( )── "V3_FT01"
```

Con los dos tanques llenos, `V3_FT01` se activa al instante y se mantiene 10 s después de que uno vuelva a llenar.

## FB `Actuadores` (ramas del lazo)

V3, V5 y V7 son normalmente abiertas: la bobina en 1 **cierra** la válvula. Cada bobina conserva además sus ramas de modo manual y de los lazos de nivel, que no se dibujan aquí.

### V3, retorno a T1 (%Q0.6)

```
──┬── (ramas de modo manual y de los lazos de nivel) ────────────────────────────────────────────┬──( )── "Val_V3_In_T1"
  └──┤ ├── "PID_Data"."Habilitar_FT01+M1" ──┤/├── "V3_FT01" ──┤/├── "perturbacion_FT01" ─────────┘
```

### V5, entrada a T2 (%Q0.7)

```
──┬── (ramas de modo manual y de los lazos de nivel) ──────────────┬──( )── "Valv_V5_IN_T2"
  └──┤ ├── "PID_Data"."Habilitar_FT01+M1" ──┤ ├── "T2_alto" ───────┘
```

### V7, entrada a T3 (%Q1.0)

```
──┬── (ramas de modo manual y de los lazos de nivel) ──────────────┬──( )── "Val_V7_IN_T3"
  └──┤ ├── "PID_Data"."Habilitar_FT01+M1" ──┤ ├── "T3_alto" ───────┘
```

### V10 y V12, desagües

Sin rama del lazo de caudal: durante el lazo quedan abiertas y desaguan de forma continua.

### Bomba y velocidad

```
──┤/├── #Emergencia ──┬──┤ ├── #Modo_manual ──┤ ├── #Bomba_hmi ──┬──[ "Sens_Analog_DB".PT01_OUT >= 20.0 ]──( )── "On_Bomba_M1"   (%Q0.0)
                      └──┤ ├── #PID_Bomba ────────────────────────┘

──[NORM_X 0.0 .. 60.0 : #Vel_variador_hmi]──[SCALE_X 0 .. 27648]── %QW80   (consigna del V20)
```

El comparador es la protección contra la marcha en seco: con T1 por debajo de 20 cm la bomba no arranca, en ningún modo. Detalle en [docs/04](../docs/04-logica-de-niveles.md#protección-de-la-bomba-nivel-de-t1).
