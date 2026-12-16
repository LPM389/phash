# Resumen de resultados

Entorno: python 3.9.6, numpy 2.0.2, pillow 11.3.0, scipy 1.13.1, imagehash 4.3.2

## Tiempos

```
{
  "sesiones": 1,
  "primera_sesion": "2026-12-10 14:11:39",
  "ultima_sesion": "2026-12-10 21:45:47",
  "imagenes_correctas": 100000,
  "de_ellas_con_transformaciones": 20000,
  "intentos_con_error": 0,
  "segundos_huellas": 27248.1,
  "horas_huellas": 7.57,
  "imagenes_por_segundo": 3.67,
  "procesos": [
    8
  ],
  "versiones": [
    "python 3.9.6; numpy 2.0.2; pillow 11.3.0; scipy 1.13.1; imagehash 4.3.2; tfg 0.2.0"
  ],
  "segundos_experimento_b": 63.8
}
```

## Experimento B (colisiones)

```
{
  "imagenes_en_muestra": 100000,
  "imagenes_no_procesadas": 0,
  "imagenes_procesadas": 100000,
  "duplicados_exactos_eliminados": 5,
  "imagenes": 99995,
  "pares": 4999450015,
  "media_bits": 31.428214956160534,
  "desviacion_bits": 4.1445522460199244,
  "media_norm": 0.49106585869000835,
  "desviacion_norm": 0.06475862884406132,
  "distancia_min": 0,
  "distancia_max": 62,
  "pares_con_distancia_impar": 99994,
  "huellas_distintas": 99976,
  "huellas_con_peso_distinto_de_32": 7,
  "proporcion_unos_bit_0": 0.99997999899995,
  "pares_listados": 3989,
  "pares_listados_posible_casi_duplicado": 134,
  "umbral_listado": 10,
  "pares_hasta_umbral_listado": 3989,
  "segundos_calculo": 63.8
}
```

## Concentración de los pares cercanos en pocas imágenes

```
{
  "umbral": 10,
  "pares": 3989,
  "imagenes_en_algun_par": 4783,
  "imagenes_en_un_solo_par": 3724,
  "maximo_de_pares_de_una_imagen": 27,
  "imagenes_mas_repetidas": 100,
  "pares_con_alguna_de_las_mas_repetidas": 977,
  "pares_aislados": 1387
}
```

## Imágenes volteadas verticalmente (posición 8)

```
{
  "imagenes": 99995,
  "posicion": 8,
  "proporcion_unos_original": 0.624241212060603,
  "proporcion_unos_volteada": 0.3744487224361218,
  "proporcion_que_cambia": 0.992449622481124,
  "distancia_media_original_volteada_bits": 31.540737036851844,
  "distancia_media_original_volteada_norm": 0.49282401620081007
}
```

## Posiciones de la huella y relaciones entre ellas

```
{
  "imagenes": 99995,
  "proporcion_esperada": 0.49206349206349204,
  "posiciones_a_mas_de": {
    "0.01": 21,
    "0.02": 11
  },
  "posiciones_mas_alejadas": [
    {
      "posicion": 8,
      "fila_dct": 1,
      "columna_dct": 0,
      "proporcion_unos": 0.6242
    },
    {
      "posicion": 10,
      "fila_dct": 1,
      "columna_dct": 2,
      "proporcion_unos": 0.4146
    },
    {
      "posicion": 34,
      "fila_dct": 4,
      "columna_dct": 2,
      "proporcion_unos": 0.4569
    },
    {
      "posicion": 26,
      "fila_dct": 3,
      "columna_dct": 2,
      "proporcion_unos": 0.5216
    },
    {
      "posicion": 32,
      "fila_dct": 4,
      "columna_dct": 0,
      "proporcion_unos": 0.5187
    },
    {
      "posicion": 12,
      "fila_dct": 1,
      "columna_dct": 4,
      "proporcion_unos": 0.4656
    },
    {
      "posicion": 18,
      "fila_dct": 2,
      "columna_dct": 2,
      "proporcion_unos": 0.4662
    },
    {
      "posicion": 20,
      "fila_dct": 2,
      "columna_dct": 4,
      "proporcion_unos": 0.4691
    },
    {
      "posicion": 16,
      "fila_dct": 2,
      "columna_dct": 0,
      "proporcion_unos": 0.5142
    },
    {
      "posicion": 36,
      "fila_dct": 4,
      "columna_dct": 4,
      "proporcion_unos": 0.4714
    }
  ],
  "correlacion_esperada": -0.016129032258064516,
  "parejas_de_posiciones": 1953,
  "parejas_con_correlacion_mayor_de": {
    "0.1": 62,
    "0.2": 19
  },
  "parejas_mas_relacionadas": [
    {
      "posiciones": [
        2,
        16
      ],
      "correlacion": 0.2849
    },
    {
      "posiciones": [
        2,
        18
      ],
      "correlacion": -0.3052
    },
    {
      "posiciones": [
        4,
        20
      ],
      "correlacion": -0.2956
    },
    {
      "posiciones": [
        6,
        22
      ],
      "correlacion": -0.2821
    },
    {
      "posiciones": [
        32,
        34
      ],
      "correlacion": -0.2633
    },
    {
      "posiciones": [
        16,
        18
      ],
      "correlacion": -0.2543
    },
    {
      "posiciones": [
        48,
        50
      ],
      "correlacion": -0.2493
    },
    {
      "posiciones": [
        7,
        23
      ],
      "correlacion": -0.2453
    },
    {
      "posiciones": [
        5,
        21
      ],
      "correlacion": -0.2415
    },
    {
      "posiciones": [
        14,
        30
      ],
      "correlacion": -0.2406
    }
  ]
}
```

## Incertidumbre: recuento por submuestras y por bloques de imágenes

```
serie,umbral,pares,cociente_peso_fijo_dc,submuestras_pares_min,submuestras_pares_max,submuestras_cociente_dc_min,submuestras_cociente_dc_mediana,submuestras_cociente_dc_max,bloques_pares_min,bloques_pares_max,bloques_cociente_dc_min,bloques_cociente_dc_mediana,bloques_cociente_dc_max
todos,0,25,,0,1,,,,0,4,,,
todos,2,69,,0,1,,,,2,9,,,
todos,4,117,,0,1,,,,6,11,,,
todos,6,285,,0,4,,,,9,21,,,
todos,8,859,136.429,0,5,,,,28,60,,,
todos,10,3989,20.670,4,12,,,,216,251,17.907,20.397,20.812
todos,12,25890,6.754,48,78,5.009,6.837,8.140,1550,1684,6.471,6.538,7.030
todos,14,183284,3.516,404,515,3.101,3.561,3.952,11015,11888,3.381,3.499,3.649
todos,16,1177275,2.332,2839,3059,2.250,2.334,2.424,72483,74776,2.298,2.340,2.370
todos,18,6338483,1.766,15396,16396,1.716,1.761,1.827,392286,400117,1.749,1.762,1.783
todos,20,27972450,1.457,68673,71683,1.431,1.454,1.493,1739167,1762538,1.449,1.456,1.469
sin_marcados,0,8,,0,0,,,,0,1,,,
sin_marcados,2,35,,0,1,,,,2,5,,,
sin_marcados,4,65,,0,1,,,,3,5,,,
sin_marcados,6,207,,0,3,,,,5,14,,,
sin_marcados,8,749,118.958,0,4,,,,24,47,,,
sin_marcados,10,3855,19.976,4,12,,,,212,237,17.576,19.567,19.653
sin_marcados,12,25740,6.715,48,78,5.009,6.785,8.140,1538,1670,6.421,6.513,6.971
sin_marcados,14,183114,3.513,404,515,3.101,3.561,3.952,11010,11873,3.379,3.496,3.645
sin_marcados,16,1177089,2.332,2839,3059,2.250,2.334,2.424,72471,74760,2.297,2.340,2.370
sin_marcados,18,6338283,1.766,15396,16396,1.716,1.761,1.827,392270,400099,1.749,1.762,1.783
sin_marcados,20,27972243,1.457,68672,71681,1.431,1.454,1.493,1739162,1762519,1.449,1.456,1.469

```

## Revisión visual de los pares cercanos

```
distancia,posible_casi_duplicado,pares,seleccionados,misma,escena,distintas,duda,sin_clasificar,prop_misma,margen95_misma,estimados_misma,prop_escena,margen95_escena,estimados_escena
0,no,8,8,0,0,8,0,0,0.0000,0.0000,0.0,0.0000,0.0000,0.0
0,si,17,17,5,2,10,0,0,0.2941,0.0000,5.0,0.1176,0.0000,2.0
1,no,2,2,0,0,2,0,0,0.0000,0.0000,0.0,0.0000,0.0000,0.0
2,no,25,25,0,0,25,0,0,0.0000,0.0000,0.0,0.0000,0.0000,0.0
2,si,17,17,5,0,12,0,0,0.2941,0.0000,5.0,0.0000,0.0000,0.0
4,no,30,30,0,0,30,0,0,0.0000,0.0000,0.0,0.0000,0.0000,0.0
4,si,18,18,3,4,11,0,0,0.1667,0.0000,3.0,0.2222,0.0000,4.0
6,no,142,142,0,2,140,0,0,0.0000,0.0000,0.0,0.0141,0.0000,2.0
6,si,26,26,2,0,24,0,0,0.0769,0.0000,2.0,0.0000,0.0000,0.0
8,no,542,400,2,0,398,0,0,0.0050,0.0035,2.7,0.0000,0.0000,0.0
8,si,32,32,3,0,29,0,0,0.0938,0.0000,3.0,0.0000,0.0000,0.0
10,no,3106,400,0,0,400,0,0,0.0000,0.0000,0.0,0.0000,0.0000,0.0
10,si,24,24,2,1,21,0,0,0.0833,0.0000,2.0,0.0417,0.0000,1.0

```

## Licencias de las imágenes procesadas

```
licencia,imagenes
https://creativecommons.org/licenses/by/2.0/,100000

```

## Contraste con los modelos

```
umbral,pares_observados,tasa_observada,pares_sin_casi_duplicados,tasa_sin_casi_duplicados,p_binomial,esperados_binomial,cociente_obs_binomial,cociente_sin_cd_binomial,p_peso_fijo,esperados_peso_fijo,cociente_obs_peso_fijo,cociente_sin_cd_peso_fijo,p_peso_fijo_dc,esperados_peso_fijo_dc,cociente_obs_peso_fijo_dc,cociente_sin_cd_peso_fijo_dc,rev_misma_fotografia,rev_misma_escena,rev_pares_sin_misma_fotografia,rev_pares_sin_relacion,rev_cociente_sin_misma_binomial,rev_cociente_sin_relacion_binomial,rev_cociente_sin_misma_peso_fijo,rev_cociente_sin_relacion_peso_fijo,rev_cociente_sin_misma_peso_fijo_dc,rev_cociente_sin_relacion_peso_fijo_dc
0,25,5.0006e-09,8,1.6002e-09,5.4210e-20,2.71e-10,,,5.4567e-19,2.728e-09,,,1.0913e-18,5.456e-09,,,5.0,2.0,20.0,18.0,,,,,,
2,69,1.3802e-08,35,7.0008e-09,1.1281e-16,5.64e-07,,,5.5931e-16,2.796e-06,,,1.0837e-15,5.418e-06,,,10.0,2.0,59.0,57.0,,,,,,
4,117,2.3403e-08,65,1.3001e-08,3.6815e-14,0.0001841,,,1.3480e-13,0.0006739,,,2.5279e-13,0.001264,,,13.0,6.0,104.0,98.0,,,,,,
6,285,5.7006e-08,207,4.1405e-08,4.5145e-12,0.02257,,,1.3559e-11,0.06779,,,2.4584e-11,0.1229,,,15.0,8.0,270.0,262.0,,,,,,
8,859,1.7182e-07,749,1.4982e-07,2.7813e-10,1.391,617.757,538.649,7.1917e-10,3.595,238.912,208.318,1.2594e-09,6.296,136.429,118.958,20.7,8.0,838.3,830.3,602.863,597.110,233.152,230.927,133.139,131.869
10,3989,7.9789e-07,3855,7.7108e-07,9.9825e-09,49.91,79.929,77.244,2.2847e-08,114.2,34.923,33.750,3.8600e-08,193,20.670,19.976,22.7,9.0,3966.3,3957.3,79.474,79.293,34.724,34.645,20.553,20.506
12,25890,5.1786e-06,25740,5.1486e-06,2.2833e-07,1142,22.680,22.549,4.7094e-07,2354,10.996,10.933,7.6675e-07,3833,6.754,6.715,,,,,,,,,,
14,183284,3.6661e-05,183114,3.6627e-05,3.5347e-06,1.767e+04,10.372,10.362,6.6528e-06,3.326e+04,5.511,5.505,1.0426e-05,5.212e+04,3.516,3.513,,,,,,,,,,
16,1177275,2.3548e-04,1177089,2.3544e-04,3.8665e-05,1.933e+05,6.090,6.089,6.7022e-05,3.351e+05,3.513,3.513,1.0098e-04,5.048e+05,2.332,2.332,,,,,,,,,,
18,6338483,1.2678e-03,6338283,1.2678e-03,3.0869e-04,1.543e+06,4.107,4.107,4.9632e-04,2.481e+06,2.554,2.554,7.1809e-04,3.59e+06,1.766,1.766,,,,,,,,,,
20,27972450,5.5951e-03,27972243,5.5951e-03,1.8450e-03,9.224e+06,3.033,3.033,2.7673e-03,1.383e+07,2.022,2.022,3.8407e-03,1.92e+07,1.457,1.457,,,,,,,,,,
```

## Experimento A (robustez)

```
transformacion,familia,parametro,n,media_bits,media_norm,mediana,p95,max,prop_identica,no_detectada_t0,no_detectada_t2,no_detectada_t4,no_detectada_t6,no_detectada_t8,no_detectada_t10,no_detectada_t12,no_detectada_t14,no_detectada_t16,no_detectada_t18,no_detectada_t20
jpeg_90,jpeg,90,20000,0.0836,0.0013,0,0,16,0.959300,0.040700,0.000400,0.000250,0.000200,0.000100,0.000050,0.000050,0.000050,0.000000,0.000000,0.000000
jpeg_70,jpeg,70,20000,0.1308,0.0020,0,2,26,0.936900,0.063100,0.000850,0.000400,0.000200,0.000200,0.000200,0.000150,0.000050,0.000050,0.000050,0.000050
jpeg_50,jpeg,50,20000,0.1581,0.0025,0,2,24,0.923550,0.076450,0.001050,0.000400,0.000250,0.000200,0.000200,0.000150,0.000100,0.000100,0.000050,0.000050
jpeg_30,jpeg,30,20000,0.2160,0.0034,0,2,16,0.897450,0.102550,0.003000,0.000950,0.000450,0.000300,0.000300,0.000300,0.000150,0.000000,0.000000,0.000000
jpeg_10,jpeg,10,20000,0.5561,0.0087,0,2,32,0.756050,0.243950,0.022350,0.005350,0.002450,0.001700,0.000950,0.000550,0.000250,0.000150,0.000050,0.000050
recorte_02,recorte,0.02,20000,4.6624,0.0728,4,8,18,0.031750,0.968250,0.755100,0.406300,0.148800,0.040250,0.009400,0.002350,0.000600,0.000150,0.000000,0.000000
recorte_05,recorte,0.05,20000,10.9712,0.1714,10,18,34,0.000300,0.999700,0.994000,0.961050,0.866700,0.690700,0.474600,0.274400,0.133550,0.057150,0.022350,0.007450
recorte_10,recorte,0.1,20000,20.2258,0.3160,20,28,40,0.000100,0.999900,0.999850,0.999550,0.997300,0.990850,0.973300,0.934650,0.865500,0.754100,0.596450,0.427250
recorte_20,recorte,0.2,20000,29.6579,0.4634,30,38,48,0.000050,0.999950,0.999950,0.999950,0.999950,0.999850,0.999600,0.999200,0.997550,0.993850,0.984150,0.962900
escala_025,escala,0.25,20000,0.1292,0.0020,0,2,14,0.937150,0.062850,0.000850,0.000300,0.000200,0.000200,0.000150,0.000050,0.000000,0.000000,0.000000,0.000000
escala_050,escala,0.5,20000,0.1066,0.0017,0,2,20,0.948300,0.051700,0.000550,0.000250,0.000200,0.000200,0.000100,0.000100,0.000100,0.000050,0.000050,0.000000
escala_075,escala,0.75,20000,0.0888,0.0014,0,0,18,0.956850,0.043150,0.000350,0.000300,0.000200,0.000150,0.000100,0.000050,0.000050,0.000050,0.000000,0.000000
escala_150,escala,1.5,20000,0.0810,0.0013,0,0,14,0.960750,0.039250,0.000350,0.000250,0.000200,0.000200,0.000200,0.000050,0.000000,0.000000,0.000000,0.000000
escala_200,escala,2.0,20000,0.0789,0.0012,0,0,18,0.961900,0.038100,0.000400,0.000300,0.000250,0.000150,0.000100,0.000050,0.000050,0.000050,0.000000,0.000000
ruido_02,ruido,2,20000,0.1147,0.0018,0,2,28,0.944850,0.055150,0.000700,0.000350,0.000250,0.000200,0.000200,0.000150,0.000050,0.000050,0.000050,0.000050
ruido_05,ruido,5,20000,0.1644,0.0026,0,2,28,0.920950,0.079050,0.001350,0.000450,0.000400,0.000200,0.000150,0.000150,0.000150,0.000050,0.000050,0.000050
ruido_10,ruido,10,20000,0.2728,0.0043,0,2,20,0.868800,0.131200,0.003200,0.000600,0.000400,0.000250,0.000250,0.000200,0.000200,0.000050,0.000050,0.000000
ruido_20,ruido,20,20000,0.4968,0.0078,0,2,24,0.764100,0.235900,0.009950,0.001200,0.000400,0.000250,0.000200,0.000150,0.000100,0.000100,0.000050,0.000050
```

## Proporción de unos por posición

```
posicion,proporcion_unos
0,0.999980
1,0.498155
2,0.472854
3,0.496315
4,0.483104
5,0.499115
6,0.480004
7,0.497205
8,0.624241
9,0.499645
10,0.414631
11,0.493825
12,0.465553
13,0.493125
14,0.474784
15,0.495785
16,0.514246
17,0.495055
18,0.466233
19,0.497235
20,0.469143
21,0.496885
22,0.475604
23,0.491255
24,0.471904
25,0.492525
26,0.521556
27,0.495595
28,0.508745
29,0.493325
30,0.504235
31,0.490335
32,0.518716
33,0.495375
34,0.456903
35,0.494505
36,0.471374
37,0.492255
38,0.489144
39,0.487904
40,0.494745
41,0.493695
42,0.504045
43,0.493005
44,0.496185
45,0.490445
46,0.488334
47,0.488634
48,0.502385
49,0.493395
50,0.479314
51,0.495085
52,0.491395
53,0.491745
54,0.488824
55,0.491195
56,0.486564
57,0.492015
58,0.502785
59,0.491025
60,0.493575
61,0.489994
62,0.492515
63,0.489084
```

## Proporción de unos por posición, original y volteada

```
posicion,fila_dct,columna_dct,proporcion_unos_original,proporcion_unos_volteada,proporcion_que_cambia
0,0,0,0.999980,0.999980,0.000000
1,0,1,0.498155,0.498565,0.012891
2,0,2,0.472854,0.472094,0.010621
3,0,3,0.496315,0.495365,0.021991
4,0,4,0.483104,0.483084,0.021081
5,0,5,0.499115,0.499455,0.031422
6,0,6,0.480004,0.480564,0.032822
7,0,7,0.497205,0.496945,0.044042
8,1,0,0.624241,0.374449,0.992450
9,1,1,0.499645,0.495005,0.972309
10,1,2,0.414631,0.581049,0.972659
11,1,3,0.493825,0.497595,0.958198
12,1,4,0.465553,0.526236,0.953708
13,1,5,0.493125,0.495305,0.938027
14,1,6,0.474784,0.512826,0.932827
15,1,7,0.495785,0.490215,0.919036
16,2,0,0.514246,0.514436,0.009010
17,2,1,0.495055,0.495945,0.029711
18,2,2,0.466233,0.466813,0.024041
19,2,3,0.497235,0.498365,0.039352
20,2,4,0.469143,0.468893,0.037892
21,2,5,0.496885,0.496485,0.054283
22,2,6,0.475604,0.476524,0.057343
23,2,7,0.491255,0.491625,0.070654
24,3,0,0.471904,0.525796,0.983479
25,3,1,0.492525,0.499985,0.960288
26,3,2,0.521556,0.471674,0.963888
27,3,3,0.495595,0.494455,0.951488
28,3,4,0.508745,0.482454,0.948697
29,3,5,0.493325,0.494425,0.936407
30,3,6,0.504235,0.484174,0.931347
31,3,7,0.490335,0.494585,0.919416
32,4,0,0.518716,0.519456,0.018261
33,4,1,0.495375,0.496175,0.046882
34,4,2,0.456903,0.458043,0.038422
35,4,3,0.494505,0.495115,0.053613
36,4,4,0.471374,0.472334,0.054223
37,4,5,0.492255,0.493675,0.067163
38,4,6,0.489144,0.490695,0.070834
39,4,7,0.487904,0.488494,0.083114
40,5,0,0.494745,0.500575,0.972499
41,5,1,0.493695,0.495025,0.942057
42,5,2,0.504045,0.486974,0.948657
43,5,3,0.493005,0.494755,0.935537
44,5,4,0.496185,0.491795,0.934677
45,5,5,0.490445,0.494765,0.920506
46,5,6,0.488334,0.495015,0.915726
47,5,7,0.488634,0.494735,0.904245
48,6,0,0.502385,0.502405,0.029061
49,6,1,0.493395,0.493425,0.064513
50,6,2,0.479314,0.480024,0.055393
51,6,3,0.495085,0.495005,0.069323
52,6,4,0.491395,0.493085,0.069973
53,6,5,0.491745,0.492245,0.083704
54,6,6,0.488824,0.490935,0.085634
55,6,7,0.491195,0.491875,0.099845
56,7,0,0.486564,0.506655,0.959918
57,7,1,0.492015,0.493735,0.923686
58,7,2,0.502785,0.484894,0.933777
59,7,3,0.491025,0.493485,0.918766
60,7,4,0.493575,0.490745,0.917616
61,7,5,0.489994,0.488934,0.903365
62,7,6,0.492515,0.487964,0.900375
63,7,7,0.489084,0.490035,0.887994
```

## Pares más cercanos (primeros 40)

```
distancia,distancia_aux_256,posible_casi_duplicado,id_a,id_b,url_a,url_b
0,30,si,e470f3c004bee70d,685c77c8a2a77833,https://open-images-dataset.s3.amazonaws.com/test/e470f3c004bee70d.jpg,https://open-images-dataset.s3.amazonaws.com/test/685c77c8a2a77833.jpg
0,62,si,e470f3c004bee70d,76d8c99650562daf,https://open-images-dataset.s3.amazonaws.com/test/e470f3c004bee70d.jpg,https://open-images-dataset.s3.amazonaws.com/test/76d8c99650562daf.jpg
0,70,no,e470f3c004bee70d,c7fabbec15b7801a,https://open-images-dataset.s3.amazonaws.com/test/e470f3c004bee70d.jpg,https://open-images-dataset.s3.amazonaws.com/validation/c7fabbec15b7801a.jpg
0,22,si,19bbb554aefe920e,97faa828975487c3,https://open-images-dataset.s3.amazonaws.com/validation/19bbb554aefe920e.jpg,https://open-images-dataset.s3.amazonaws.com/test/97faa828975487c3.jpg
0,60,si,685c77c8a2a77833,76d8c99650562daf,https://open-images-dataset.s3.amazonaws.com/test/685c77c8a2a77833.jpg,https://open-images-dataset.s3.amazonaws.com/test/76d8c99650562daf.jpg
0,66,no,685c77c8a2a77833,c7fabbec15b7801a,https://open-images-dataset.s3.amazonaws.com/test/685c77c8a2a77833.jpg,https://open-images-dataset.s3.amazonaws.com/validation/c7fabbec15b7801a.jpg
0,86,no,16375112e0fc2c68,07e851446f46a17e,https://open-images-dataset.s3.amazonaws.com/validation/16375112e0fc2c68.jpg,https://open-images-dataset.s3.amazonaws.com/test/07e851446f46a17e.jpg
0,32,si,76442dddc8acd091,9f8265e1383dc0d9,https://open-images-dataset.s3.amazonaws.com/test/76442dddc8acd091.jpg,https://open-images-dataset.s3.amazonaws.com/test/9f8265e1383dc0d9.jpg
0,2,si,c85b5ed44747477d,5f2d5171d46676df,https://open-images-dataset.s3.amazonaws.com/test/c85b5ed44747477d.jpg,https://open-images-dataset.s3.amazonaws.com/test/5f2d5171d46676df.jpg
0,140,no,0c7cd3d21a5438dc,2e03cf0123d37dff,https://open-images-dataset.s3.amazonaws.com/test/0c7cd3d21a5438dc.jpg,https://open-images-dataset.s3.amazonaws.com/test/2e03cf0123d37dff.jpg
0,56,si,5e9cc607bf910826,5d5fdab537a1d97e,https://open-images-dataset.s3.amazonaws.com/test/5e9cc607bf910826.jpg,https://open-images-dataset.s3.amazonaws.com/test/5d5fdab537a1d97e.jpg
0,94,no,5e9cc607bf910826,0203bb91c43ad34c,https://open-images-dataset.s3.amazonaws.com/test/5e9cc607bf910826.jpg,https://open-images-dataset.s3.amazonaws.com/test/0203bb91c43ad34c.jpg
0,16,si,5e9cc607bf910826,4da58f8857a9dddb,https://open-images-dataset.s3.amazonaws.com/test/5e9cc607bf910826.jpg,https://open-images-dataset.s3.amazonaws.com/test/4da58f8857a9dddb.jpg
0,14,si,7bdea80a624f6ee9,f68a4e41c8d8f444,https://open-images-dataset.s3.amazonaws.com/test/7bdea80a624f6ee9.jpg,https://open-images-dataset.s3.amazonaws.com/validation/f68a4e41c8d8f444.jpg
0,8,si,76d8c99650562daf,c7fabbec15b7801a,https://open-images-dataset.s3.amazonaws.com/test/76d8c99650562daf.jpg,https://open-images-dataset.s3.amazonaws.com/validation/c7fabbec15b7801a.jpg
0,0,si,6e01451d1af7cd14,b1fc67bc9e043edf,https://open-images-dataset.s3.amazonaws.com/test/6e01451d1af7cd14.jpg,https://open-images-dataset.s3.amazonaws.com/validation/b1fc67bc9e043edf.jpg
0,2,si,77364a3b65b100d0,35533660e847d141,https://open-images-dataset.s3.amazonaws.com/test/77364a3b65b100d0.jpg,https://open-images-dataset.s3.amazonaws.com/test/35533660e847d141.jpg
0,60,si,5d5fdab537a1d97e,0203bb91c43ad34c,https://open-images-dataset.s3.amazonaws.com/test/5d5fdab537a1d97e.jpg,https://open-images-dataset.s3.amazonaws.com/test/0203bb91c43ad34c.jpg
0,66,no,5d5fdab537a1d97e,4da58f8857a9dddb,https://open-images-dataset.s3.amazonaws.com/test/5d5fdab537a1d97e.jpg,https://open-images-dataset.s3.amazonaws.com/test/4da58f8857a9dddb.jpg
0,2,si,5d77807dcab2d7a8,5e4509d4d693d88d,https://open-images-dataset.s3.amazonaws.com/validation/5d77807dcab2d7a8.jpg,https://open-images-dataset.s3.amazonaws.com/test/5e4509d4d693d88d.jpg
0,114,no,ff35ca641681f222,8903f2299aac5057,https://open-images-dataset.s3.amazonaws.com/test/ff35ca641681f222.jpg,https://open-images-dataset.s3.amazonaws.com/test/8903f2299aac5057.jpg
0,0,si,950f6348c12b996c,31f04a0796f04723,https://open-images-dataset.s3.amazonaws.com/test/950f6348c12b996c.jpg,https://open-images-dataset.s3.amazonaws.com/test/31f04a0796f04723.jpg
0,4,si,7426e0d8b9307358,484cb2a78d0c5e60,https://open-images-dataset.s3.amazonaws.com/test/7426e0d8b9307358.jpg,https://open-images-dataset.s3.amazonaws.com/validation/484cb2a78d0c5e60.jpg
0,106,no,0203bb91c43ad34c,4da58f8857a9dddb,https://open-images-dataset.s3.amazonaws.com/test/0203bb91c43ad34c.jpg,https://open-images-dataset.s3.amazonaws.com/test/4da58f8857a9dddb.jpg
0,2,si,984d97627400b68b,c7a1ea533b9a0e54,https://open-images-dataset.s3.amazonaws.com/test/984d97627400b68b.jpg,https://open-images-dataset.s3.amazonaws.com/test/c7a1ea533b9a0e54.jpg
1,136,no,0c7cd3d21a5438dc,2d3ec41df7cc9168,https://open-images-dataset.s3.amazonaws.com/test/0c7cd3d21a5438dc.jpg,https://open-images-dataset.s3.amazonaws.com/test/2d3ec41df7cc9168.jpg
1,114,no,2e03cf0123d37dff,2d3ec41df7cc9168,https://open-images-dataset.s3.amazonaws.com/test/2e03cf0123d37dff.jpg,https://open-images-dataset.s3.amazonaws.com/test/2d3ec41df7cc9168.jpg
2,74,no,e470f3c004bee70d,625d0b925b14378e,https://open-images-dataset.s3.amazonaws.com/test/e470f3c004bee70d.jpg,https://open-images-dataset.s3.amazonaws.com/test/625d0b925b14378e.jpg
2,72,no,e470f3c004bee70d,e8cd097394822bf7,https://open-images-dataset.s3.amazonaws.com/test/e470f3c004bee70d.jpg,https://open-images-dataset.s3.amazonaws.com/test/e8cd097394822bf7.jpg
2,58,si,11a166bee60957ef,4da74fa890fb88d5,https://open-images-dataset.s3.amazonaws.com/test/11a166bee60957ef.jpg,https://open-images-dataset.s3.amazonaws.com/test/4da74fa890fb88d5.jpg
2,92,no,685c77c8a2a77833,625d0b925b14378e,https://open-images-dataset.s3.amazonaws.com/test/685c77c8a2a77833.jpg,https://open-images-dataset.s3.amazonaws.com/test/625d0b925b14378e.jpg
2,94,no,685c77c8a2a77833,e8cd097394822bf7,https://open-images-dataset.s3.amazonaws.com/test/685c77c8a2a77833.jpg,https://open-images-dataset.s3.amazonaws.com/test/e8cd097394822bf7.jpg
2,4,si,6c379725ff7a9219,d649a6f54586b3e9,https://open-images-dataset.s3.amazonaws.com/test/6c379725ff7a9219.jpg,https://open-images-dataset.s3.amazonaws.com/test/d649a6f54586b3e9.jpg
2,80,no,16375112e0fc2c68,7a33339130a7d2e9,https://open-images-dataset.s3.amazonaws.com/validation/16375112e0fc2c68.jpg,https://open-images-dataset.s3.amazonaws.com/test/7a33339130a7d2e9.jpg
2,80,no,16375112e0fc2c68,30e73e5a1201fd5a,https://open-images-dataset.s3.amazonaws.com/validation/16375112e0fc2c68.jpg,https://open-images-dataset.s3.amazonaws.com/test/30e73e5a1201fd5a.jpg
2,38,si,76442dddc8acd091,05d9cbaa98d33f8d,https://open-images-dataset.s3.amazonaws.com/test/76442dddc8acd091.jpg,https://open-images-dataset.s3.amazonaws.com/test/05d9cbaa98d33f8d.jpg
2,70,no,636961ee4e7d5ddf,5e1037dd0722b447,https://open-images-dataset.s3.amazonaws.com/test/636961ee4e7d5ddf.jpg,https://open-images-dataset.s3.amazonaws.com/validation/5e1037dd0722b447.jpg
2,24,si,09f729bdd6529f70,a6375dc7a0430d03,https://open-images-dataset.s3.amazonaws.com/test/09f729bdd6529f70.jpg,https://open-images-dataset.s3.amazonaws.com/test/a6375dc7a0430d03.jpg
2,8,si,8f4ed011587e71d9,169a8ce221c79494,https://open-images-dataset.s3.amazonaws.com/validation/8f4ed011587e71d9.jpg,https://open-images-dataset.s3.amazonaws.com/test/169a8ce221c79494.jpg
2,82,no,4bbfa1b1e368d252,30e73e5a1201fd5a,https://open-images-dataset.s3.amazonaws.com/test/4bbfa1b1e368d252.jpg,https://open-images-dataset.s3.amazonaws.com/test/30e73e5a1201fd5a.jpg
```
