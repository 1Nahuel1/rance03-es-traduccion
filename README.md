# Rance 03 — Traducción al Español

Parche de traducción al español de **Rance 03** (AliceSoft).

Este repositorio contiene **el texto traducido y las herramientas** para generar los
archivos traducidos a partir de **tu propia copia legítima del juego**. No se
distribuyen archivos de datos del juego (AIN, EX, AFA) ni el ejecutable: el parche
se construye en tu equipo.

[![Invítame a un café en Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/zhaskk829)

> Comprá el juego original para apoyar a sus creadores. Este es un proyecto de
> traducción hecho por aficionados y no incluye material con copyright.

---

## Contenido

| Archivo | Descripción |
|---|---|
| `fuente/mensajes.json` | 32.622 mensajes de la historia (`m[]`), por ID. |
| `fuente/es.json` | 1.058 cadenas de sistema, interfaz y combate (`s[]`). |
| `fuente/ex/*.json` | 26 diccionarios de tablas EX: objetos, monstruos, habilidades, tiendas, ciudades y frases de combate (4.284 cadenas). |
| `fuente/pact_es.json` | 69 rótulos del menú de Configuración. |
| `herramientas/instalar.py` | Genera (y opcionalmente instala) los tres archivos traducidos. |
| `portproton/Rance03.exe.ppdb` | Configuración probada de PortProton. |
| `docs/INSTALACION.md` | Guía paso a paso. |
| `docs/PORT_PROTON.md` | Configuración de PortProton en Linux. |
| `docs/PROBLEMAS.md` | Errores comunes y soluciones. |
| `docs/VERIFICACION.md` | Estadísticas, hashes y comprobación de integridad. |

---

## Requisitos

- **Rance 03** instalado. La base usada para esta traducción es la **versión en inglés
  (MangaGamer)**: los diccionarios de las tablas EX y del menú de Config están en
  inglés→español. Con la versión japonesa la historia se traduce igual, pero las
  tablas y el Config quedan en japonés.
- **Python 3.10 o superior**.
- **AliceTools 0.13.0** ([descarga](https://github.com/nunuhara/alice-tools/releases)).
- **Linux:** Wine (el script lo usa para ejecutar `alice.exe`).
- **Windows:** nada extra, el script ejecuta `alice.exe` directamente.
- **PortProton** (recomendado en Linux) para jugar.

---

## Instalación rápida

```bash
git clone https://github.com/1Nahuel1/rance03-es-traduccion.git
cd rance03-es-traduccion

python3 herramientas/instalar.py \
  --game-dir "/ruta/a/Rance 3" \
  --alice /ruta/a/alice-tools-0.13.0/alice.exe \
  --install
```

Eso es todo. El script:

1. Hace **backup** de tus `Rance03.ain`, `Rance03.ex` y `Rance03Pact.afa` en `backup/`.
2. Genera las versiones traducidas en `salida/`.
3. Las copia a la carpeta del juego.

Después lanzá el juego normalmente (en Linux, desde PortProton: ver
[`docs/PORT_PROTON.md`](docs/PORT_PROTON.md)).

### Partidas guardadas

Podés seguir usando tus partidas:

- Las creadas con el **juego base en inglés** cargan normalmente.
- Las creadas con la **versión 1.0.0** de este parche también: la 1.0.1 corrige
  el cuelgue al entrar a la torre de M Land sin invalidar los saves.
- La 1.0.2 solo agrega las frases de combate: no toca el `.ain` ni el `.pact`, así
  que también carga cualquier partida anterior.
- Si actualizás desde una versión anterior, volvé a ejecutar el instalador con
  `--install` sobre la carpeta del juego (el script hace backup antes).

### Sin instalar (solo generar)

```bash
python3 herramientas/instalar.py \
  --game-dir "/ruta/a/Rance 3" \
  --alice /ruta/a/alice-tools-0.13.0/alice.exe
```

Los archivos quedan en `salida/` para que los copies a mano.

### Windows

```bat
py herramientas\instalar.py --game-dir "C:\Juegos\Rance 3" --alice "C:\alice-tools\alice.exe" --install --no-wine
```

### Si ya aplicaste el parche y querés regenerarlo limpio

Usá una copia sin parchear como base:

```bash
python3 herramientas/instalar.py --game-dir "/ruta/a/Rance 3" --base-dir "/ruta/a/copia/original" --alice ... --install
```

Los backups que genera el script también sirven como `--base-dir`.

---

## Configuración de PortProton (importante)

Resumen; detalle en [`docs/PORT_PROTON.md`](docs/PORT_PROTON.md).

1. Agregá `Rance03.exe` a PortProton.
2. Elegí **Wine/Proton:** `PROTON_LG` y **Prefix:** `DEFAULT` (o uno dedicado).
3. Copiá `portproton/Rance03.exe.ppdb` junto a `Rance03.exe`.
4. Lanzá el juego **desde PortProton**, no con el Wine del sistema.

El juego **no funciona con DXVK** (pantalla negra). El `.ppdb` incluido fuerza
WineD3D con `WINEDLLOVERRIDES="d3d9=b,dxgi=b"`, que es la configuración que
funciona.

---

## Qué está traducido

| Parte | Cantidad |
|---|---|
| Historia, narración y diálogos | 32.622 mensajes |
| Interfaz, menús, combate, objetos | 1.058 cadenas |
| Tablas EX (objetos, monstruos, habilidades, tiendas, ciudades, mapas, frases de combate) | 4.284 cadenas |
| Menú de Configuración | 69 rótulos |

Incluye también todos los textos de las 21 tablas EX visibles (nombres de
objetos, descripciones, monstruos, habilidades, ciudades, posadas, telones,
resultados de combate, frases de los personajes en combate, etc.).

---

## Qué NO está traducido (y por qué)

- **Cadenas internas del motor (`s[]` en japonés, ~773):** son claves que el
  código usa para buscar recursos, no texto visible. Traducirlas rompe el juego
  al arrancar con `【CALLMETHOD】命令 / NULLオブジェクトからメソッドが呼び出されました`.
  Ejemplos: `s[1031]="かなみ"` (nombre interno de Kanami) y `s[2081]="デカントf"`
  (monstruo). Se dejan intactas a propósito.
- **Rótulos del Config incrustados en imagen:** `TEXT SPEED`, `SCREEN SIZE`,
  `MAGNIFICATION`, `GAME SPEED`, `Slow`, `Fast`, `Reset` están dibujados dentro de
  las imágenes de las páginas `.pactex`. Cambiarlos requiere editar gráficos, no
  texto. El resto de la pantalla de Config sí está en español.
- **Tildes, ñ y signos de apertura:** el motor usa CP932 y no los muestra bien, así
  que el texto va sin acentos (`traduccion` en vez de `traducción`) y sin `¿`/`¡`.
  No es un error del parche, es una limitación del motor.
- **Nombres propios:** se mantienen en su forma original (Rance, Sill, Kanami,
  Lia, Shizuka...).
- **Voces:** siguen en japonés; no se modificó ningún audio.

---

## Problemas comunes

| Síntoma | Solución |
|---|---|
| `Sys43VM Error` / `CALLMETHOD` al arrancar | Versión antigua del parche que traducía claves internas. Actualizá el repo y regenerá con `instalar.py`. |
| `CALLMETHOD` al entrar a la torre de M Land | Bug de la 1.0.0. Actualizá a la 1.0.1 y regenerá los archivos. |
| Pantalla negra al lanzar | DXVK no funciona con este juego. Usá el `.ppdb` incluido (WineD3D). |
| El texto sigue en inglés | No se copiaron los archivos, o se copiaron a otra carpeta. Revisá que `Rance03.ain` en la carpeta del juego pese ~2.617.977 bytes. |
| Faltan acentos | Es intencional (CP932). Ver arriba. |
| Las tablas EX siguen en japonés | Tu copia base no es la versión en inglés; los diccionarios EX son inglés→español. |
| Error al ejecutar `alice.exe` | Falta Wine (Linux) o la ruta a `alice.exe` es incorrecta. |

Más detalle en [`docs/PROBLEMAS.md`](docs/PROBLEMAS.md).

---

## Verificación

El build de referencia (reproducible byte a byte desde los originales) da:

| Archivo | Tamaño | SHA256 |
|---|---|---|
| `Rance03.ain` | 2.617.977 | `8b00fde97a54820bfc0474ec4d2a4c16471ef07e744698d0e3bc52e0c88eeaf3` |
| `Rance03.ex` | 180.510 | `b267f0e11d8f685dedc3adbb3826180b3e6e7d5082b0d815d3093c5442d552b0` |
| `Rance03Pact.afa` | 226.032 | `f49acd7127e292a076763d71ae2e72c6498e596618ebbcd45c87f140d064d769` |

Plataforma probada: PortProton `PROTON_LG_10-28`, WineD3D. Detalles en
[`docs/VERIFICACION.md`](docs/VERIFICACION.md).

---

## Cómo funciona

1. **Historia e interfaz:** se genera un archivo de edición con `m[id]` y `s[id]`
   en español y se aplica con `alice ain edit` sobre tu `Rance03.ain`.
2. **Tablas EX:** se vuelca tu `Rance03.ex` con `alice ex dump`, se sustituyen solo
   las cadenas de texto de cada tabla usando los diccionarios de `fuente/ex/` y se
   reconstruye con `alice ex build`.
3. **Configuración:** se extrae tu `Rance03Pact.afa` con `alice ar extract`, se
   reemplazan solo los valores `テキスト = "..."` y se reempaqueta con `alice ar pack`.

En ningún paso se descarga ni se incluye contenido del juego.

---

## Estado

- Traducción completa y aplicada.
- Verificada en PortProton: título, prólogo, menús, configuración y combate.
- Se aceptan correcciones de redacción y erratas: abrí un *issue* con la captura y
  el texto original.

## Apoyar el proyecto

Si la traducción te resultó útil, podés invitarme un café en Ko-fi:

**https://ko-fi.com/zhaskk829**

## Licencia y aviso legal

El código de las herramientas está bajo licencia MIT (ver `LICENSE`).

La traducción es un trabajo de aficionados. **Rance 03** y todos sus personajes y
materiales son propiedad de **AliceSoft**. Este repositorio no incluye archivos
originales del juego y no pretende sustituir a la copia legítima. Si te gusta el
juego, compralo.
