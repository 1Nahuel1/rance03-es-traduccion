# Verificación

Datos del build de referencia, generado desde los archivos originales con
`herramientas/instalar.py`.

## Hashes

| Archivo | Tamaño | MD5 | SHA256 |
|---|---|---|---|
| `Rance03.ain` | 2.617.974 | `32d20dd9a399a16614ecb59271a68f21` | `5c4c421e91022d9f5d520fdffaebe82bd296445f7167da47740b7b9c38fe35c9` |
| `Rance03.ex` | 178.574 | `076dad2b452c1fe540dec3d1e645cd2c` | `f6d1617dd1729c1225f303746eca52b3e76f3f50bfb810fb6dd83f04b727f253` |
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
| Cadenas traducidas (`s[]`) | 1.057 |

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

## Prueba en juego

Verificado en PortProton con `PROTON_LG_10-28` y WineD3D:

- Menú de título en español.
- Prólogo y diálogos en español.
- Menú de Configuración con pestañas y opciones en español.
- Tablas de objetos, monstruos y tiendas en español.
- Sin errores `Sys43VM`.

## Estadísticas de la traducción

| Componente | Cadenas |
|---|---|
| Historia (`m[]`) | 32.622 |
| Interfaz y sistema (`s[]`) | 1.057 |
| Tablas EX | 3.021 |
| Configuración (Pact) | 69 |
| **Total** | **36.769** |
