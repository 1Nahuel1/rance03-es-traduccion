# Verificación

Datos del build de referencia, generado desde los archivos originales con
`herramientas/instalar.py`.

## Hashes

| Archivo | Tamaño | MD5 | SHA256 |
|---|---|---|---|
| `Rance03.ain` | 2.617.977 | `7944c31e506f60e62d308d443f2a5edc` | `8b00fde97a54820bfc0474ec4d2a4c16471ef07e744698d0e3bc52e0c88eeaf3` |
| `Rance03.ex` | 180.510 | `1fb1981b5956449ada0e3bd9e6aed9c3` | `b267f0e11d8f685dedc3adbb3826180b3e6e7d5082b0d815d3093c5442d552b0` |
| `Rance03Pact.afa` | 226.032 | `252a472203bf0db862481c66de66e641` | `f49acd7127e292a076763d71ae2e72c6498e596618ebbcd45c87f140d064d769` |

## Reproducibilidad

Construido dos veces desde los originales, el resultado coincide **byte a byte**
(mismos MD5 y SHA256). Si tu copia base es la misma versión del juego, tus hashes
deberían coincidir.

Si no coinciden pero el juego funciona, no es un problema: puede cambiar el orden
interno de las tablas según la versión de AliceTools.

## Integridad del AIN

Volcado de texto del `Rance03.ain` traducido:

```bash
wine alice.exe ain dump -t -o /tmp/volcado.txt salida/Rance03.ain
grep -c '^;m\[' /tmp/volcado.txt   # 32704
grep -c '^;s\[' /tmp/volcado.txt   # 64226
```

| Comprobación | Esperado |
|---|---|
| Entradas `m[]` | 32.704 |
| Entradas `s[]` | 64.226 |
| Mensajes traducidos (`m[]`) | 32.622 |
| Cadenas traducidas (`s[]`) | 1.058 |

Los 82 `m[]` restantes son mensajes internos que el juego deja intactos.

## Claves internas que NO deben traducirse

Estas cadenas son claves del motor, no texto visible. Si aparecen traducidas, el
juego falla al arrancar con `NULLオブジェクトからメソッドが呼び出されました`:

```
;s[1031] = "かなみ"      # nombre interno de Kanami (LookupCharacterEnglishName)
;s[2081] = "デカントf"   # efecto de monstruo (setMonsterEffectOffset)
```

Comprobación rápida:

```bash
grep -m1 '^;s\[1031\]' /tmp/volcado.txt
grep -m1 '^;s\[2081\]' /tmp/volcado.txt
```

Ambas deben seguir en japonés.

## Dungeon de M Land (`TOWER` / `TORRE`)

El `Rance03.ex` tiene que contener las dos tablas del dungeon:

```
table ダンジョンTORRE = { ... }   # la que usa el juego
table ダンジョンTOWER = { ... }   # alias para partidas del juego base en inglés
```

y en `ダンジョン情報` la fila tiene que empezar con `{ "TORRE", "TORRE", ... }`.
La cadena `s[4455]` del `Rance03.ain` tiene que ser `"TORRE"`.

Comprobación:

```bash
wine alice.exe ex dump -o /tmp/ex.x salida/Rance03.ex
grep -c '^table ダンジョンTORRE\|^table ダンジョンTOWER' /tmp/ex.x   # 2
grep -m1 '^;s\[4455\]' /tmp/volcado.txt                            # "TORRE"
```

## Frases de combate (`システムボイス情報`)

Las frases que los personajes dicen durante el combate ("barks") no están en
`s[]` ni en `m[]`: viven en la tabla EX `システムボイス情報` (1.266 filas,
1.007 textos únicos, 23 personajes). Está traducida en
`fuente/ex/システムボイス情報.json`.

- La primera columna (`playerId`) es el nombre interno del personaje: **no** se
  traduce, el instalador la protege.
- 348 de las frases reutilizan la misma traducción que ya existía en `s[]`, para
  que una misma línea se lea igual en el log y en la tabla.
- Igual que el resto del EX, el texto va en ASCII sin tildes.

Comprobación:

```bash
wine alice.exe ex dump -o /tmp/ex.x salida/Rance03.ex
awk '/^table システムボイス情報/{f=1;next} f&&/^}/{exit} f' /tmp/ex.x | grep -c '{'   # 1266
```

La tabla tiene 1.266 filas en el original y en la traducción, y el resto de las
109 tablas del `.ex` quedan idénticas.

## Prueba en juego

Verificado en PortProton con `PROTON_LG_10-28` y WineD3D:

- Menú de título en español.
- Prólogo y diálogos en español.
- Menú de Configuración con pestañas y opciones en español.
- Tablas de objetos, monstruos y tiendas en español.
- Sin errores `Sys43VM`.
- Viaje a M Land y entrada al dungeon `TORRE` (con partida creada con la 1.0.0).
- Combate y salida de la torre sin cuelgues.
- Frases de combate en español (`Kanami: "Llego Kanami Kentou!"`), sin restos en
  inglés en el log.

## Estadísticas de la traducción

| Componente | Cadenas |
|---|---|
| Historia (`m[]`) | 32.622 |
| Interfaz y sistema (`s[]`) | 1.058 |
| Tablas EX | 4.284 |
| Configuración (Pact) | 69 |
| **Total** | **38.033** |
