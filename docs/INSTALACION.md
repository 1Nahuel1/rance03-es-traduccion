# Instalación paso a paso

Guía detallada para aplicar la traducción al español de **Rance 03**.

---

## 1. Requisitos

| Necesitás | Detalle |
|---|---|
| Rance 03 instalado | Versión en inglés (MangaGamer). Es la base de la traducción. |
| Python 3.10+ | `python3 --version` |
| AliceTools 0.13.0 | `alice.exe` de [nunuhara/alice-tools](https://github.com/nunuhara/alice-tools/releases) |
| Wine (solo Linux) | `wine --version` |
| Git | Para clonar el repo (o descargá el ZIP) |

En Arch/Manjaro: `sudo pacman -S python wine git`.
En Debian/Ubuntu: `sudo apt install python3 wine git`.

---

## 2. Descargar el repositorio

```bash
git clone https://github.com/1Nahuel1/rance03-es-traduccion.git
cd rance03-es-traduccion
```

Si preferís no usar Git, descargá el ZIP desde GitHub y descomprimilo.

---

## 3. Identificar la carpeta del juego

Tiene que contener estos archivos:

```
Rance03.exe
Rance03.ain
Rance03.ex
Rance03Pact.afa
```

Ejemplo en Linux: `/mnt/disco_externo/Rance 3`
Ejemplo en Windows: `C:\Juegos\Rance 3`

> Si tu carpeta tiene otros nombres (`Rance03D3D9.exe`, etc.), no importa:
> lo que necesita el script son los tres archivos `.ain`, `.ex` y `.afa`.

---

## 4. Ejecutar el instalador

### Linux

```bash
python3 herramientas/instalar.py \
  --game-dir "/mnt/disco_externo/Rance 3" \
  --alice /mnt/disco_externo/alice-tools-0.13.0/alice.exe \
  --install
```

### Windows

```bat
py herramientas\instalar.py --game-dir "C:\Juegos\Rance 3" --alice "C:\alice-tools-0.13.0\alice.exe" --install --no-wine
```

### Qué hace exactamente

1. Busca `Rance03.ain`, `Rance03.ex` y `Rance03Pact.afa` en la carpeta indicada
   (sin distinguir mayúsculas/minúsculas).
2. Copia los originales a `backup/` con fecha y hora.
3. Genera en `salida/`:
   - `Rance03.ain` con 32.622 mensajes + 1.058 cadenas en español.
   - `Rance03.ex` con las tablas (objetos, monstruos, habilidades, tiendas...).
   - `Rance03Pact.afa` con los rótulos del menú de Configuración.
4. Copia los tres archivos a la carpeta del juego.

Salida esperada:

```
[ain] Rance03.ain
  1057 cadenas + 32622 mensajes
  OK -> .../salida/Rance03.ain (2617974 bytes)

[ex] Rance03.ex
  3021 cadenas sustituidas en las tablas
  OK -> .../salida/Rance03.ex (178574 bytes)

[pact] Rance03Pact.afa
  69 rotulos de configuracion traducidos
  OK -> .../salida/Rance03Pact.afa (226032 bytes)
```

---

## 5. Jugar

- **Linux:** lanzá el juego desde **PortProton** (ver [`PORT_PROTON.md`](PORT_PROTON.md)).
- **Windows:** lanzá `Rance03.exe` normalmente.

---

## Opciones del script

| Opción | Para qué sirve |
|---|---|
| `--game-dir` | Carpeta del juego (obligatorio). |
| `--base-dir` | Carpeta con los originales sin parchear. Útil si ya aplicaste el parche y querés rehacerlo limpio. |
| `--alice` | Ruta a `alice.exe`. Si está en el `PATH`, se detecta solo. |
| `--wine` | Comando de Wine (por defecto `wine`). |
| `--no-wine` | Ejecuta `alice.exe` directamente (Windows). |
| `--install` | Copia al juego (con backup). Sin esto, solo genera en `salida/`. |
| `--solo ain\|ex\|pact` | Genera solo un componente. |

---

## Instalación manual (sin `--install`)

1. Ejecutá el script sin `--install`.
2. Copiá el contenido de `salida/` a la carpeta del juego, reemplazando:
   - `Rance03.ain`
   - `Rance03.ex`
   - `Rance03Pact.afa`

Antes, guardá una copia de los originales.

---

## Desinstalar

Restaurá los backups:

```bash
cp backup/Rance03.ain.*.bak       "/ruta/a/Rance 3/Rance03.ain"
cp backup/Rance03.ex.*.bak        "/ruta/a/Rance 3/Rance03.ex"
cp backup/Rance03Pact.afa.*.bak   "/ruta/a/Rance 3/Rance03Pact.afa"
```

O volvé a copiar los originales de tu instalación/copia de seguridad.

---

## Comprobar que se aplicó

```bash
ls -l "/ruta/a/Rance 3/Rance03.ain"
```

Debe pesar **2.617.977 bytes**. Si pesa ~2.342.442, sigue el original inglés.

También podés comparar hashes:

```bash
sha256sum "/ruta/a/Rance 3/Rance03.ain" "/ruta/a/Rance 3/Rance03.ex" "/ruta/a/Rance 3/Rance03Pact.afa"
```

Ver [`VERIFICACION.md`](VERIFICACION.md) para los valores esperados.
