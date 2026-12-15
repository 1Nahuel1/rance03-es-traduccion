# Problemas comunes

## El juego no arranca y muestra una ventana de error `Sys43VM Error`

Texto del error:

```
【NULL CALLMETHOD】命令
NULLオブジェクトからメソッドが呼び出されました
```

**Causa:** se tradujeron cadenas internas del motor. El juego usa algunos `s[]`
en japonés como **claves** para buscar recursos (nombres de personaje, efectos de
monstruo...). Si se traducen, la búsqueda devuelve NULL y el motor se cae al
arrancar.

**Solución:** usá la versión actual de este repositorio. `fuente/es.json` excluye
a propósito esas cadenas (por ejemplo `s[1031]="かなみ"` y `s[2081]="デカントf"`).
Regenerá los archivos con `herramientas/instalar.py`.

Si venías de una versión anterior, restaurá primero los originales:

```bash
cp backup/Rance03.ain.*.bak "/ruta/a/Rance 3/Rance03.ain"
```

y volvé a ejecutar el instalador.

---

## Se cuelga al entrar a la torre de M Land

Texto del error:

```
【CALLMETHOD】命令
NULLオブジェクトからメソッドが呼び出されました
```

**Causa:** el dungeon de M Land se llama `TOWER` en el juego base y `TORRE` en
esta traducción. El identificador se guarda **dentro de la partida** (en
`g_dungeon`), así que las partidas creadas con la versión 1.0.0 del parche
llevaban `TORRE` mientras el juego pedía `TOWER`. La búsqueda devolvía `-1` y el
motor llamaba a un método sobre NULL.

**Solución:** usá la versión actual del parche. El instalador genera:

- `Rance03.ex` con la tabla `ダンジョンTORRE` (la que usa el juego) y un alias
  `ダンジョンTOWER` para las partidas del juego base en inglés.
- `Rance03.ain` con `s[4455] = "TORRE"` (el id que se usa al entrar a la torre).

Con eso cargan las partidas de la 1.0.0 y las del juego base en inglés creadas
dentro de la torre. No hace falta empezar una partida nueva.

Si el cuelgue sigue apareciendo, regenerá los tres archivos desde originales
limpios (ver [`INSTALACION.md`](INSTALACION.md)) y verificá los hashes en
[`VERIFICACION.md`](VERIFICACION.md).

---

## Pantalla negra al lanzar

**Causa:** DXVK no funciona con este juego.

**Solución:** forzá WineD3D. Copiá `portproton/Rance03.exe.ppdb` junto al
ejecutable o exportá:

```bash
WINEDLLOVERRIDES="d3d9=b,dxgi=b"
```

Ver [`PORT_PROTON.md`](PORT_PROTON.md).

---

## El texto sigue en inglés

1. Comprobá el tamaño del archivo:

   ```bash
   ls -l "/ruta/a/Rance 3/Rance03.ain"
   ```

   Tiene que pesar **2.617.974 bytes**. Si pesa ~2.342.442, es el original inglés.

2. Comprobá que estás editando la carpeta correcta (a veces hay dos instalaciones).

3. Si el juego tiene otro nombre de archivo en mayúsculas/minúsculas, el script ya
   lo detecta; pero al copiar a mano en Linux importa (`rance03.ain` ≠ `Rance03.ain`).

---

## Las tablas siguen en japonés (objetos, monstruos, tiendas)

Los diccionarios EX son **inglés → español** porque la base usada es la versión en
inglés de MangaGamer. Si tu copia es la japonesa, el historial se traduce (va por
ID) pero las tablas no coinciden.

**Solución:** usá la versión en inglés del juego como base.

---

## Faltan tildes, ñ, `¿` y `¡`

Es intencional. El motor usa la codificación **CP932** (japonés) y no representa
correctamente esos caracteres: se ven como símbolos raros o directamente no se
dibujan.

Por eso la traducción está escrita sin acentos (`traduccion`, `mas`, `pequeno`) y
sin signos de apertura. Es una limitación del motor, no un error de la traducción.

---

## Aparecen caracteres raros o cuadrados

Puede pasar si:

- se editó el texto con un editor que guardó en UTF-8 en lugar de CP932;
- se copió un archivo generado por otra herramienta.

Regenerá los archivos con `herramientas/instalar.py` y no edites `salida/` a mano
sin volver a compilar.

---

## `alice.exe` falla o no se encuentra

- En Linux, asegurate de tener Wine: `wine --version`.
- Pasá la ruta completa: `--alice /ruta/a/alice-tools-0.13.0/alice.exe`.
- En Windows usá `--no-wine`.
- Usá **AliceTools 0.13.0**; otras versiones pueden cambiar el formato de los
  comandos.

---

## El script se detiene en `[ex]` con un error

Suele ser que el `Rance03.ex` base no es el esperado (por ejemplo, de otra versión
del juego) o que `alice.exe` no puede escribir en la carpeta temporal.

- Probá con `--base-dir` apuntando a una copia original.
- Verificá espacio libre en `/tmp`.
- Ejecutá de nuevo; el mensaje de error indica el comando que falló.

---

## El juego arranca pero el menú de Configuración tiene partes en inglés

`TEXT SPEED`, `SCREEN SIZE`, `MAGNIFICATION`, `GAME SPEED`, `Slow`, `Fast` y
`Reset` están **incrustados como imagen** en las páginas `.pactex`, no son texto.
Cambiarlos requiere editar gráficos. El resto del Config sí está en español.

---

## Cómo reportar un error de traducción

Abrí un *issue* con:

1. Captura de pantalla.
2. Dónde ocurre (prólogo, ciudad, combate, menú...).
3. El texto en español que viste y, si lo sabés, el original en inglés.

Con eso se corrige `mensajes.json` o el diccionario correspondiente y se
regenera el parche.
