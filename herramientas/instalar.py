#!/usr/bin/env python3
"""
Aplica la traduccion al espanol de Rance 03 sobre TU propia copia del juego.

Genera tres archivos a partir de los originales que tengas instalados:
    Rance03.ain         (texto de la historia + cadenas del motor)
    Rance03.ex          (tablas: objetos, monstruos, habilidades, tiendas...)
    Rance03Pact.afa     (paginas del menu de configuracion)

No se descarga ningun archivo del juego: todo se construye en tu equipo usando
tus archivos originales como base.

Uso:
    python3 herramientas/instalar.py --game-dir "/ruta/a/Rance 3"
    python3 herramientas/instalar.py --game-dir "/ruta/a/Rance 3" --install

En Windows (sin Wine):
    py herramientas\\instalar.py --game-dir "C:\\Juegos\\Rance 3" --install --no-wine
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FUENTE = RAIZ / "fuente"
SALIDA = RAIZ / "salida"
BACKUP = RAIZ / "backup"

LIMPIAR = {
    "á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u",
    "Á": "A", "É": "E", "Í": "I", "Ó": "O", "Ú": "U",
    "à": "a", "è": "e", "ì": "i", "ò": "o", "ù": "u",
    "â": "a", "ê": "e", "î": "i", "ô": "o", "û": "u",
    "ä": "a", "ë": "e", "ï": "i", "ö": "o", "ü": "u",
    "Ä": "A", "Ë": "E", "Ï": "I", "Ö": "O", "Ü": "U",
    "ñ": "n", "Ñ": "N", "ç": "c", "Ç": "C",
    "¿": "", "¡": "", "«": '"', "»": '"',
    "–": "-", "—": "-", "…": "...", "“": '"', "”": '"',
    "‘": "'", "’": "'",
}


def limpiar(texto: str) -> str:
    """Deja el texto en lo que el motor (CP932) sabe mostrar."""
    texto = "".join(LIMPIAR.get(c, c) for c in texto)
    fuera = []
    for c in texto:
        if ord(c) < 128:
            fuera.append(c)
            continue
        try:
            c.encode("cp932")
        except UnicodeEncodeError:
            fuera.append("?")
        else:
            fuera.append(c)
    return "".join(fuera)


def escapar(t: str) -> str:
    return (t.replace("\\", "\\\\").replace('"', '\\"')
            .replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t"))


class Alice:
    def __init__(self, ruta: Path, wine: str | None):
        self.ruta = ruta
        self.wine = wine

    def __call__(self, *args):
        cmd = ([self.wine] if self.wine else []) + [str(self.ruta), *map(str, args)]
        r = subprocess.run(cmd, capture_output=True, text=True,
                           env={**os.environ, "WINEDEBUG": "-all"})
        salida = "\n".join(
            l for l in (r.stdout + r.stderr).splitlines()
            if "lsfg" not in l and "wineusb" not in l and "rpcss" not in l
        )
        return r.returncode, salida


def buscar(directorio: Path, nombre: str) -> Path | None:
    """Busca un archivo sin distinguir mayusculas (Linux es sensible)."""
    quiero = nombre.lower()
    for f in directorio.iterdir():
        if f.is_file() and f.name.lower() == quiero:
            return f
    return None


def construir_ain(alice: Alice, base: Path, destino: Path, trabajo: Path) -> Path:
    cadenas = json.loads((FUENTE / "es.json").read_text(encoding="utf-8"))
    mensajes = json.loads((FUENTE / "mensajes.json").read_text(encoding="utf-8"))

    lineas = [f's[{k}] = "{escapar(limpiar(v))}"'
              for k, v in sorted(cadenas.items(), key=lambda kv: int(kv[0]))]
    lineas += [f'm[{k}] = "{escapar(limpiar(v))}"'
               for k, v in sorted(mensajes.items(), key=lambda kv: int(kv[0]))]

    edit = trabajo / "ain_es.txt"
    edit.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print(f"  {len(cadenas)} cadenas + {len(mensajes)} mensajes")

    rc, msg = alice("ain", "edit", "-t", edit, "-o", destino, base)
    if rc != 0 or not destino.exists():
        raise SystemExit(f"ERROR construyendo el AIN:\n{msg}")
    return destino


# El dungeon de M Land se llama "TOWER" en el juego base y "TORRE" en la
# traduccion. El id se guarda dentro de la partida (g_dungeon), asi que las
# partidas hechas con el parche 1.0.0 guardan "TORRE" y las del juego base en
# ingles guardan "TOWER". Se deja la tabla con el id nuevo y un alias con el
# viejo para que las dos puedan cargar el mapa.
DUNGEON_VIEJO = "TOWER"
DUNGEON_NUEVO = "TORRE"


def compat_dungeon(lineas: list[str]) -> tuple[list[str], int]:
    """Renombra el dungeon TOWER a TORRE y deja una tabla alias ダンジョンTOWER."""
    salida, i, cambios = [], 0, 0
    en_info = False
    tabla = f"table ダンジョン{DUNGEON_VIEJO} = {{"

    while i < len(lineas):
        linea = lineas[i]

        if linea.startswith(tabla):
            bloque = [linea]
            i += 1
            while i < len(lineas):
                bloque.append(lineas[i])
                i += 1
                if bloque[-1].startswith("};"):
                    break
            salida.append(f"table ダンジョン{DUNGEON_NUEVO} = {{\n")
            salida.extend(bloque[1:])
            salida.append("\n")
            salida.extend(bloque)          # alias con el id viejo
            cambios += 1
            continue

        if linea.startswith("table ダンジョン情報 = {"):
            en_info = True
        elif linea.startswith("};"):
            en_info = False
        elif en_info:
            m = re.match(r'(\s*\{ )"([^"]*)"(, )"([^"]*)"', linea)
            if m and m.group(2) == DUNGEON_VIEJO:
                segundo = m.group(4)
                if segundo == DUNGEON_VIEJO:
                    segundo = DUNGEON_NUEVO
                linea = (f'{m.group(1)}"{DUNGEON_NUEVO}"{m.group(3)}'
                         f'"{segundo}"' + linea[m.end():])
                cambios += 1

        salida.append(linea)
        i += 1

    return salida, cambios


def construir_ex(alice: Alice, base: Path, destino: Path, trabajo: Path) -> Path:
    dump = trabajo / "ex_dump.x"
    rc, msg = alice("ex", "dump", "-o", dump, base)
    if rc != 0 or not dump.exists():
        raise SystemExit(f"ERROR volcando el EX:\n{msg}")

    diccionarios = {}
    for archivo in (FUENTE / "ex").glob("*.json"):
        diccionarios[archivo.stem] = json.loads(archivo.read_text(encoding="utf-8"))

    lineas = dump.read_text(encoding="utf-8").splitlines(keepends=True)

    # Las tablas que declaran "indexed string" usan la primera columna como ID
    # interno del motor. Traducirla rompe las busquedas (por ejemplo el dungeon
    # "TOWER" de M Land deja el juego colgado en NULL).
    protegidas = set()
    tabla_actual = None
    for linea in lineas:
        m = re.match(r"^table (\S+) = \{", linea)
        if m:
            tabla_actual = m.group(1)
        elif linea.startswith("};"):
            tabla_actual = None
        elif tabla_actual and re.match(r"\s*\{ indexed string", linea):
            protegidas.add(tabla_actual)

    sufijos = re.compile(r"( ★\d+| \d+\.\d+| \d+| \+| [ΘΣΨΩ∞↑])$")
    actual, cambios = None, 0
    salida = []

    for linea in lineas:
        m = re.match(r"^table (\S+) = \{", linea)
        if m:
            actual = m.group(1)
        elif linea.startswith("};"):
            actual = None

        if actual and actual in diccionarios:
            dic = diccionarios[actual]
            seguro = {escapar(k): v for k, v in dic.items()}
            seguro.update(dic)

            def reponer(mo):
                nonlocal cambios
                crudo = mo.group(1)
                if crudo in seguro:
                    cambios += 1
                    return f'"{escapar(seguro[crudo])}"'
                resto = crudo
                for _ in range(4):
                    suf = sufijos.search(resto)
                    if not suf:
                        break
                    resto = resto[: suf.start()]
                    if resto in seguro:
                        cambios += 1
                        return f'"{escapar(seguro[resto])}{crudo[len(resto):]}"'
                return mo.group(0)

            # en las tablas con ID textual se respeta la primera columna
            if actual in protegidas:
                cabeza = re.match(r'[^"]*"(?:[^"\\]|\\.)*"', linea)
            else:
                cabeza = None

            if cabeza:
                inicio = cabeza.group(0)
                # si el ID ya venia traducido (build antiguo), se restaura
                celda = re.search(r'"((?:[^"\\]|\\.)*)"', inicio)
                if celda:
                    reverso = {v: k for k, v in diccionarios[actual].items()}
                    original = reverso.get(celda.group(1))
                    if original is not None:
                        inicio = (inicio[:celda.start(1)] + escapar(original)
                                  + inicio[celda.end(1):])
                linea = inicio + re.sub(
                    r'"((?:[^"\\]|\\.)*)"', reponer, linea[len(inicio):])
            else:
                linea = re.sub(r'"((?:[^"\\]|\\.)*)"', reponer, linea)
        salida.append(linea)

    salida, alias = compat_dungeon(salida)
    if alias:
        print(f"  dungeon {DUNGEON_VIEJO} -> {DUNGEON_NUEVO} "
              f"(+ alias con el id viejo)")

    edit = trabajo / "ex_es.x"
    edit.write_text("".join(salida), encoding="utf-8")
    print(f"  {cambios} cadenas sustituidas en las tablas")

    rc, msg = alice("ex", "build", "-o", destino, edit)
    if rc != 0 or not destino.exists():
        raise SystemExit(f"ERROR construyendo el EX:\n{msg}")
    return destino


LINEA_TEXTO = re.compile(r'^(\s*テキスト = ")(.*)(",)\s*$')


def construir_pact(alice: Alice, base: Path, destino: Path, trabajo: Path) -> Path:
    trad = json.loads((FUENTE / "pact_es.json").read_text(encoding="utf-8"))
    pact = trabajo / "pact"
    pact.mkdir(parents=True, exist_ok=True)

    # alice detecta el formato por la extension
    origen = base
    if base.suffix.lower() != ".afa":
        origen = trabajo / "pact_base.afa"
        shutil.copy2(base, origen)

    rc, msg = alice("ar", "extract", "-o", pact, origen)
    if rc != 0:
        raise SystemExit(f"ERROR extrayendo el Pact:\n{msg}")

    cambios = 0
    for f in sorted(pact.glob("*.pactex.x")):
        lineas = f.read_text(encoding="utf-8").splitlines(keepends=True)
        tocado = False
        for i, linea in enumerate(lineas):
            m = LINEA_TEXTO.match(linea)
            if not m:
                continue
            nuevo = trad.get(m.group(2))
            if nuevo is not None:
                lineas[i] = f'{m.group(1)}{nuevo}{m.group(3)}\n'
                cambios += 1
                tocado = True
        if tocado:
            f.write_text("".join(lineas), encoding="utf-8")

    print(f"  {cambios} rotulos de configuracion traducidos")

    empaquetado = trabajo / "pack" / "pactex"
    empaquetado.mkdir(parents=True, exist_ok=True)
    manifiesto = trabajo / "manifest.txt"
    manifiesto.write_text(
        "#BATCHPACK\n"
        f"{destino}\n"
        f"{pact},x,{empaquetado},pactex\n",
        encoding="utf-8",
    )
    rc, msg = alice("ar", "pack", manifiesto)
    if rc != 0 or not destino.exists():
        raise SystemExit(f"ERROR empaquetando el Pact:\n{msg}")
    return destino


def respaldar(archivo: Path) -> None:
    BACKUP.mkdir(parents=True, exist_ok=True)
    from datetime import datetime
    marca = datetime.now().strftime("%Y%m%d_%H%M%S")
    shutil.copy2(archivo, BACKUP / f"{archivo.name}.{marca}.bak")


def main() -> int:
    p = argparse.ArgumentParser(
        description="Aplica la traduccion al espanol de Rance 03.")
    p.add_argument("--game-dir", required=True,
                   help='carpeta del juego (contiene Rance03.ain, Rance03.ex y Rance03Pact.afa)')
    p.add_argument("--base-dir", default=None,
                   help="carpeta con los originales sin parchear (por defecto: --game-dir)")
    p.add_argument("--alice", default=os.environ.get("ALICE", "alice.exe"),
                   help="ruta a alice.exe de AliceTools (por defecto: alice.exe del PATH)")
    p.add_argument("--wine", default="wine",
                   help="comando de Wine a usar (por defecto: wine)")
    p.add_argument("--no-wine", action="store_true",
                   help="ejecutar alice.exe directamente (Windows)")
    p.add_argument("--install", action="store_true",
                   help="copiar los archivos generados al juego (hace backup antes)")
    p.add_argument("--solo", choices=["ain", "ex", "pact"], default=None,
                   help="construir solo un componente")
    args = p.parse_args()

    juego = Path(args.game_dir).expanduser().resolve()
    base_dir = Path(args.base_dir).expanduser().resolve() if args.base_dir else juego
    if not juego.is_dir():
        raise SystemExit(f"No existe la carpeta: {juego}")
    if not base_dir.is_dir():
        raise SystemExit(f"No existe la carpeta base: {base_dir}")

    alice_exe = Path(args.alice).expanduser()
    if not alice_exe.exists():
        encontrado = shutil.which(args.alice)
        if not encontrado:
            raise SystemExit(
                "No encuentro alice.exe. Descarga AliceTools 0.13.0 y pasa "
                "--alice /ruta/a/alice.exe")
        alice_exe = Path(encontrado)

    wine = None if (args.no_wine or os.name == "nt") else args.wine
    alice = Alice(alice_exe, wine)

    print(f"Juego:  {juego}")
    print(f"Base:   {base_dir}")
    print(f"Alice:  {alice_exe}" + (f" (via {wine})" if wine else ""))

    SALIDA.mkdir(parents=True, exist_ok=True)
    trabajo = Path(tempfile.mkdtemp(prefix="rance03_es_"))

    tareas = [("ain", "Rance03.ain", construir_ain),
              ("ex", "Rance03.ex", construir_ex),
              ("pact", "Rance03Pact.afa", construir_pact)]

    generados = []
    try:
        for clave, nombre, funcion in tareas:
            if args.solo and args.solo != clave:
                continue
            original = buscar(base_dir, nombre)
            if original is None:
                print(f"AVISO: no encuentro {nombre} en {base_dir}; lo salto.")
                continue
            print(f"\n[{clave}] {original.name}")
            destino = SALIDA / nombre
            funcion(alice, original, destino, trabajo)
            print(f"  OK -> {destino} ({destino.stat().st_size} bytes)")
            generados.append((nombre, destino))
    finally:
        shutil.rmtree(trabajo, ignore_errors=True)

    if not generados:
        print("\nNo se genero nada.")
        return 1

    print("\nResumen:")
    for nombre, ruta in generados:
        print(f"  {nombre:16s} {ruta}")

    if args.install:
        print("\nInstalando en el juego...")
        for nombre, ruta in generados:
            destino = buscar(juego, nombre) or (juego / nombre)
            if destino.exists():
                respaldar(destino)
            shutil.copy2(ruta, destino)
            print(f"  {destino}")
        print(f"Backups en: {BACKUP}")
    else:
        print("\nNo se copio nada al juego. Agrega --install para instalarlo,")
        print("o copia a mano los archivos de la carpeta salida/.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
